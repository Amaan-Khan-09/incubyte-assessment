import { Link, useLocation } from "react-router";

import { useAuth } from "../auth/AuthContext";
import { AuthForm } from "../components/AuthForm";

export function LoginPage() {
  const { login, sessionExpired } = useAuth();
  // Set when the person has just come from creating their account.
  const registeredEmail: string | undefined = useLocation().state?.registeredEmail;
  const expired = sessionExpired ? "Your session has expired. Please log in again." : undefined;

  return (
    <AuthForm
      title="Log in"
      submitLabel="Log in"
      pendingLabel="Logging in…"
      passwordAutoComplete="current-password"
      notice={registeredEmail ? "Account created. Please log in." : expired}
      initialEmail={registeredEmail}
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
