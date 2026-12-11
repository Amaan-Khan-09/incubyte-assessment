import { Link } from "react-router";

import { useAuth } from "../auth/AuthContext";
import { AuthForm } from "../components/AuthForm";

export function LoginPage() {
  const { login, sessionExpired } = useAuth();
  return (
    <AuthForm
      title="Log in"
      submitLabel="Log in"
      pendingLabel="Logging in…"
      passwordAutoComplete="current-password"
      notice={sessionExpired ? "Your session has expired. Please log in again." : undefined}
      validate={(email, password) => (email && password ? null : "Enter your email address and password.")}
      onSubmit={login}
      footer={
        <>
          New here?{" "}
          <Link to="/register" className="font-semibold text-accent underline underline-offset-4">
            Create an account
          </Link>
        </>
      }
    />
  );
}
