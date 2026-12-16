import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "./AuthContext";

// Wraps private pages. Guests are sent to /login and returned afterwards.
export default function RequireAuth({ children }) {
  const { isLoggedIn } = useAuth();
  const location = useLocation();
  if (!isLoggedIn) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  return children;
}
