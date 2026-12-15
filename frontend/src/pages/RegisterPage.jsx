import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api/client";
import { useAuth } from "../auth/AuthContext";
import { friendlyMessage } from "../api/errors";
import { validateRegistration } from "../utils/validation";
import AuthLayout from "../components/AuthLayout";
import { Alert, Button, TextField } from "../components/ui";

export default function RegisterPage() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({ email: "", password: "", confirm: "" });
  const [fieldErrors, setFieldErrors] = useState({});
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const update = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  async function handleSubmit(event) {
    event.preventDefault();
    const errors = validateRegistration(form);
    setFieldErrors(errors);
    if (Object.keys(errors).length > 0) return;

    setError("");
    setLoading(true);
    try {
      await api.register(form.email.trim(), form.password);
    } catch (err) {
      setError(friendlyMessage(err));
      setLoading(false);
      return;
    }
    // Account exists now; sign in straight away for a smoother first visit.
    try {
      await login(form.email, form.password);
      navigate("/courses", { replace: true });
    } catch {
      navigate("/login", { state: { registered: true, email: form.email.trim() } });
    }
  }

  return (
    <AuthLayout title="Create your account" subtitle="Start turning lectures into study materials.">
      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        <Alert>{error}</Alert>
        <TextField id="email" label="Email" type="email" autoComplete="email"
          value={form.email} onChange={update("email")} error={fieldErrors.email} />
        <TextField id="password" label="Password" type="password" autoComplete="new-password"
          value={form.password} onChange={update("password")} error={fieldErrors.password} />
        <TextField id="confirm" label="Confirm password" type="password" autoComplete="new-password"
          value={form.confirm} onChange={update("confirm")} error={fieldErrors.confirm} />
        <Button type="submit" className="w-full" loading={loading}>
          Create account
        </Button>
      </form>
      <p className="mt-6 text-center text-sm text-slate-500">
        Already have an account?{" "}
        <Link to="/login" className="font-medium text-indigo-600 hover:text-indigo-700">
          Sign in
        </Link>
      </p>
    </AuthLayout>
  );
}
