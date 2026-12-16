import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { friendlyMessage } from "../api/errors";
import { USE_MOCKS } from "../api/config";
import { DEMO_EMAIL, DEMO_PASSWORD } from "../api/fixtures";
import AuthLayout from "../components/AuthLayout";
import { Alert, Button, TextField } from "../components/ui";

export default function LoginPage() {
  const { login, notice } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [email, setEmail] = useState(location.state?.email || "");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    if (!email.trim() || !password) {
      setError("Please enter your email and password.");
      return;
    }
    setError("");
    setLoading(true);
    try {
      await login(email, password);
      navigate(location.state?.from || "/courses", { replace: true });
    } catch (err) {
      setError(friendlyMessage(err));
      setLoading(false);
    }
  }

  return (
    <AuthLayout title="Welcome back" subtitle="Sign in to continue studying.">
      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        {location.state?.registered && <Alert type="success">Account created. You can sign in now.</Alert>}
        {notice && !error && <Alert type="info">{notice}</Alert>}
        <Alert>{error}</Alert>

        <TextField id="email" label="Email" type="email" autoComplete="email"
          value={email} onChange={(e) => setEmail(e.target.value)} />
        <TextField id="password" label="Password" type="password" autoComplete="current-password"
          value={password} onChange={(e) => setPassword(e.target.value)} />

        <Button type="submit" className="w-full" loading={loading}>
          Sign in
        </Button>
      </form>

      {USE_MOCKS && (
        <p className="mt-4 rounded-lg bg-amber-50 p-3 text-xs text-amber-800">
          Demo account: {DEMO_EMAIL} / {DEMO_PASSWORD}
        </p>
      )}

      <p className="mt-6 text-center text-sm text-slate-500">
        New to StudyPoint?{" "}
        <Link to="/register" className="font-medium text-indigo-600 hover:text-indigo-700">
          Create an account
        </Link>
      </p>
    </AuthLayout>
  );
}
