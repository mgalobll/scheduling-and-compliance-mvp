import { useState } from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "../lib/auth";

export function LoginPage() {
  const { session, signInWithPassword, signUpWithPassword } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  if (session) {
    return <Navigate to="/dashboard" replace />;
  }

  async function handleSubmit(mode: "sign-in" | "sign-up") {
    setError(null);
    setMessage(null);
    setIsSubmitting(true);
    try {
      if (mode === "sign-in") {
        await signInWithPassword(email, password);
      } else {
        await signUpWithPassword(email, password);
        setMessage("Account created. Check your email if confirmation is enabled.");
      }
    } catch (nextError) {
      setError(nextError instanceof Error ? nextError.message : "Authentication failed.");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="panel auth-card">
        <p className="eyebrow">Supabase Auth</p>
        <h1>Login</h1>
        <p className="muted">Use email/password sign-in against your Supabase project.</p>
        <div className="form-grid">
          <label className="field">
            <span>Email</span>
            <input onChange={(event) => setEmail(event.target.value)} type="email" value={email} />
          </label>
          <label className="field">
            <span>Password</span>
            <input
              onChange={(event) => setPassword(event.target.value)}
              type="password"
              value={password}
            />
          </label>
          {error ? <p className="error-text">{error}</p> : null}
          {message ? <p className="muted">{message}</p> : null}
          <div className="toolbar-actions">
            <button
              className="primary-button"
              disabled={isSubmitting}
              onClick={() => void handleSubmit("sign-in")}
              type="button"
            >
              Sign in
            </button>
            <button
              className="secondary-button"
              disabled={isSubmitting}
              onClick={() => void handleSubmit("sign-up")}
              type="button"
            >
              Create account
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
