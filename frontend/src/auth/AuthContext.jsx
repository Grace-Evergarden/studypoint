// Keeps the logged-in student's token in memory (as agreed in docs/API.md).
// A page reload or a 401 response sends the student back to the login page.

import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";
import { api } from "../api/client";
import { setAccessToken, setUnauthorizedHandler } from "../api/http";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null); // { email }
  const [notice, setNotice] = useState(""); // message shown on the login page
  const expiryTimer = useRef(null);

  const logout = useCallback((message = "") => {
    clearTimeout(expiryTimer.current);
    setAccessToken(null);
    setUser(null);
    setNotice(message);
  }, []);

  const login = useCallback(
    async (email, password) => {
      const token = await api.login(email, password);
      setAccessToken(token.access_token);
      setUser({ email: email.trim().toLowerCase() });
      setNotice("");
      // Log out a little before the token expires so requests never fail silently.
      clearTimeout(expiryTimer.current);
      expiryTimer.current = setTimeout(
        () => logout("Your session has expired. Please sign in again."),
        Math.max(token.expires_in - 30, 1) * 1000,
      );
    },
    [logout],
  );

  useEffect(() => {
    setUnauthorizedHandler(() => logout("Your session has expired. Please sign in again."));
    return () => clearTimeout(expiryTimer.current);
  }, [logout]);

  const value = useMemo(
    () => ({ user, isLoggedIn: Boolean(user), login, logout, notice, setNotice }),
    [user, login, logout, notice],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
