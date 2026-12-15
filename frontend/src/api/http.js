// Small fetch wrapper used by every real API call.
// It adds the Bearer token, parses JSON and converts errors into ApiError.

import { API_BASE_URL } from "./config";
import { ApiError } from "./errors";

let accessToken = null;
let onUnauthorized = () => {};

export function setAccessToken(token) {
  accessToken = token;
}

// The auth context registers a callback so a 401 logs the student out.
export function setUnauthorizedHandler(handler) {
  onUnauthorized = handler;
}

export async function request(path, { method = "GET", body, auth = true } = {}) {
  const headers = {};
  if (auth && accessToken) headers.Authorization = `Bearer ${accessToken}`;

  // FormData (PDF upload) must be sent as-is so the browser sets the multipart boundary.
  let payload = body;
  if (body && !(body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }

  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, { method, headers, body: payload });
  } catch {
    throw new ApiError(0, "NETWORK_ERROR", "Network error");
  }

  if (response.status === 204) return null;

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const code = data?.error?.code || `HTTP_${response.status}`;
    const message = data?.error?.message || response.statusText;
    if (response.status === 401 && auth) onUnauthorized();
    throw new ApiError(response.status, code, message);
  }
  return data;
}
