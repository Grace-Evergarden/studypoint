import { afterEach, describe, expect, it, vi } from "vitest";
import { request, setAccessToken, setUnauthorizedHandler } from "../../src/api/http";
import { ApiError, friendlyMessage } from "../../src/api/errors";

function mockFetch(status, body) {
  const fetchMock = vi.fn().mockResolvedValue({
    ok: status >= 200 && status < 300,
    status,
    statusText: "status",
    json: () => (body === undefined ? Promise.reject(new Error("no body")) : Promise.resolve(body)),
  });
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

afterEach(() => {
  vi.unstubAllGlobals();
  setAccessToken(null);
  setUnauthorizedHandler(() => {});
});

describe("request", () => {
  it("sends JSON with the Bearer token to the configured base URL", async () => {
    const fetchMock = mockFetch(200, [{ id: 1, name: "Databases" }]);
    setAccessToken("abc");
    const data = await request("/courses", { method: "POST", body: { name: "Databases" } });

    expect(data).toEqual([{ id: 1, name: "Databases" }]);
    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toBe("http://api.test/api/v1/courses");
    expect(options.headers.Authorization).toBe("Bearer abc");
    expect(options.headers["Content-Type"]).toBe("application/json");
    expect(options.body).toBe('{"name":"Databases"}');
  });

  it("does not send the token on public routes", async () => {
    const fetchMock = mockFetch(200, {});
    setAccessToken("abc");
    await request("/auth/login", { method: "POST", body: {}, auth: false });
    expect(fetchMock.mock.calls[0][1].headers.Authorization).toBeUndefined();
  });

  it("sends FormData untouched so the browser sets the multipart boundary", async () => {
    const fetchMock = mockFetch(201, { id: 3 });
    const form = new FormData();
    await request("/courses/1/lectures", { method: "POST", body: form });
    const options = fetchMock.mock.calls[0][1];
    expect(options.body).toBe(form);
    expect(options.headers["Content-Type"]).toBeUndefined();
  });

  it("returns null for 204 No Content", async () => {
    mockFetch(204);
    expect(await request("/courses/1", { method: "DELETE" })).toBeNull();
  });

  it("turns the backend error envelope into an ApiError", async () => {
    mockFetch(404, { error: { code: "COURSE_NOT_FOUND", message: "Course not found." } });
    const error = await request("/courses/9").catch((e) => e);
    expect(error).toBeInstanceOf(ApiError);
    expect(error.status).toBe(404);
    expect(error.code).toBe("COURSE_NOT_FOUND");
    expect(friendlyMessage(error)).toBe("This course could not be found.");
  });

  it("calls the unauthorized handler on 401 for private routes only", async () => {
    const handler = vi.fn();
    setUnauthorizedHandler(handler);
    mockFetch(401, { error: { code: "INVALID_CREDENTIALS", message: "x" } });
    await request("/courses").catch(() => {});
    expect(handler).toHaveBeenCalledTimes(1);

    await request("/auth/login", { method: "POST", body: {}, auth: false }).catch(() => {});
    expect(handler).toHaveBeenCalledTimes(1); // a failed login is not a session expiry
  });

  it("reports network failures with a clear code", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    const error = await request("/courses").catch((e) => e);
    expect(error.code).toBe("NETWORK_ERROR");
    expect(friendlyMessage(error)).toMatch(/Cannot reach/);
  });
});
