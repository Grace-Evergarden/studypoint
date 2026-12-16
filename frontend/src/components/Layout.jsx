import { Link, NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { USE_MOCKS } from "../api/config";
import Logo from "./Logo";

export default function Layout() {
  const { user, logout } = useAuth();

  return (
    <div className="flex min-h-screen flex-col bg-slate-50">
      <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/90 backdrop-blur">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
          <Link to="/courses" className="flex items-center gap-2">
            <Logo />
          </Link>
          <nav className="flex items-center gap-1 sm:gap-3">
            <NavLink
              to="/courses"
              className={({ isActive }) =>
                `rounded-lg px-3 py-2 text-sm font-medium ${isActive ? "text-indigo-700" : "text-slate-600 hover:text-slate-900"}`
              }
            >
              My courses
            </NavLink>
            <span className="hidden max-w-48 truncate text-sm text-slate-500 md:inline" title={user?.email}>
              {user?.email}
            </span>
            <button
              onClick={() => logout()}
              className="rounded-lg px-3 py-2 text-sm font-medium text-slate-600 hover:bg-slate-100 hover:text-slate-900"
            >
              Log out
            </button>
          </nav>
        </div>
      </header>

      {USE_MOCKS && (
        <div className="bg-amber-100 px-4 py-1.5 text-center text-xs font-medium text-amber-900">
          Demo mode: using mock data, not the real backend or AI.
        </div>
      )}

      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6">
        <Outlet />
      </main>

      <footer className="border-t border-slate-200 py-4 text-center text-xs text-slate-400">
        StudyPoint · Group 9 · CSCI 3509
      </footer>
    </div>
  );
}
