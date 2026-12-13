import { Link, useNavigate } from "react-router";

import { useAuth } from "../auth/AuthContext";
import { AuthForm } from "../components/AuthForm";

// The same limits the API enforces; checked here for an immediate answer.
const MIN_PASSWORD_LENGTH = 8;
const MAX_PASSWORD_LENGTH = 128;
const PASSWORD_RULE = `${MIN_PASSWORD_LENGTH} to ${MAX_PASSWORD_LENGTH} characters.`;

function validate(email: string, password: string, confirmation: string): string | null {
  if (!email) return "Enter your email address.";
  if (password.length < MIN_PASSWORD_LENGTH || password.length > MAX_PASSWORD_LENGTH) {
    return `Password must be ${PASSWORD_RULE}`;
  }
  if (confirmation !== password) return "Passwords do not match.";
  return null;
}

export function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();

  async function createAccount(email: string, password: string) {
    await register(email, password);
    navigate("/login", { state: { registeredEmail: email } });
  }

  return (
    <AuthForm
      title="Create account"
      submitLabel="Create account"
      pendingLabel="Creating account…"
      passwordAutoComplete="new-password"
      passwordHint={PASSWORD_RULE}
      confirmPassword
      validate={validate}
      onSubmit={createAccount}
      footer={
        <>
          Already registered?{" "}
          <Link to="/login" className="font-semibold text-accent underline underline-offset-4">
            Log in
          </Link>
        </>
      }
    />
  );
}
