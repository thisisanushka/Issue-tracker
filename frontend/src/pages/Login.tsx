import { type FormEvent, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import { AuthPageShell } from "../components/auth/AuthPageShell";
import { Button } from "../components/Button";
import { FormError } from "../components/FormError";
import { InputField } from "../components/InputField";
import { OAuthButton } from "../components/OAuthButton";

import { useAuth } from "../hooks/useAuth";
import { useSessionBootstrap } from "../hooks/useSessionBootstrap";

import { getGoogleLoginUrl } from "../lib/env";

import { isValidEmail, isValidPasswordLength, PASSWORD_MIN_LENGTH } from "../utils/validation";

function hasAuthCookies(): boolean {
  if (typeof document === "undefined") {
    return false;
  }
  const cookie = document.cookie;
  return cookie.includes("access_token=") || cookie.includes("refresh_token=");
}

/**
 * Login page used for authenticating existing users.
 *
 * Supports email/password authentication and Google OAuth login.
 */
export function Login() {
  const navigate = useNavigate();
  const location = useLocation();
  const passwordReset = (location.state as { passwordReset?: boolean } | null)?.passwordReset;
  const { bootstrapping } = useSessionBootstrap({ enabled: hasAuthCookies() });

  const { login, loading, error, clearError } = useAuth();

  const [email, setEmail] = useState("");

  const [password, setPassword] = useState("");

  const [fieldErrors, setFieldErrors] = useState<{
    email?: string;
    password?: string;
  }>({});

  /**
   * Validate credentials and perform login.
   */
  async function handleSubmit(e: FormEvent) {
    e.preventDefault();

    clearError();

    const next: {
      email?: string;
      password?: string;
    } = {};

    if (!isValidEmail(email)) {
      next.email = "Enter a valid email address.";
    }

    if (!isValidPasswordLength(password)) {
      next.password = `Password must be at least ${PASSWORD_MIN_LENGTH} characters.`;
    }

    setFieldErrors(next);

    if (Object.keys(next).length > 0) {
      return;
    }

    try {
      await login(email.trim(), password);

      navigate("/home", { replace: true });
    } catch {
      // Error handled in auth store
    }
  }

  const googleUrl = getGoogleLoginUrl();

  if (bootstrapping) {
    return (
      <div
        className="flex min-h-[60vh] flex-col items-center justify-center gap-4"
        role="status"
        aria-live="polite"
      >
        <span className="sr-only">Checking session</span>
        <div
          className="size-10 animate-spin rounded-full border-2 border-sky-600 border-t-transparent dark:border-sky-400"
          aria-hidden
        />
      </div>
    );
  }

  return (
    <AuthPageShell subtitle="Sign in to continue">
      <div className="mb-8 hidden text-center md:block">
        <h2 className="text-xl font-semibold tracking-tight text-foreground">Sign in</h2>

        <p className="mt-1 text-sm text-muted-foreground">Use your email and password</p>
      </div>

      {passwordReset && (
        <p className="mb-4 rounded-md bg-green-50 px-4 py-3 text-sm text-green-700 dark:bg-green-950 dark:text-green-300">
          Your password has been reset. Sign in with your new password.
        </p>
      )}

      <FormError message={error} />

      <form className="mt-6 flex flex-col gap-5 md:mt-0" onSubmit={handleSubmit} noValidate>
        <InputField
          label="Email"
          name="email"
          type="email"
          autoComplete="email"
          value={email}
          onChange={(ev) => {
            setEmail(ev.target.value);

            if (fieldErrors.email) {
              setFieldErrors((f) => ({
                ...f,
                email: undefined,
              }));
            }
          }}
          error={fieldErrors.email}
        />

        <InputField
          label="Password"
          name="password"
          type="password"
          autoComplete="current-password"
          value={password}
          onChange={(ev) => {
            setPassword(ev.target.value);

            if (fieldErrors.password) {
              setFieldErrors((f) => ({
                ...f,
                password: undefined,
              }));
            }
          }}
          error={fieldErrors.password}
        />

        <div className="flex justify-end">
          <Link to="/forgot-password" className="text-sm font-medium text-primary hover:underline">
            Forgot password?
          </Link>
        </div>

        <Button type="submit" className="w-full" loading={loading}>
          Sign in
        </Button>
      </form>

      <div className="relative my-8">
        <div className="absolute inset-0 flex items-center" aria-hidden>
          <div className="w-full border-t border-border" />
        </div>

        <div className="relative flex justify-center text-xs uppercase tracking-wide">
          <span className="bg-background px-2 text-muted-foreground">Or continue with</span>
        </div>
      </div>

      <OAuthButton loginUrl={googleUrl} type="button">
        Continue with Google
      </OAuthButton>

      <p className="mt-6 text-center text-sm text-muted-foreground">
        Need an account?{" "}
        <Link to="/register" className="font-medium text-primary hover:underline">
          Create one
        </Link>
      </p>

      <p className="mt-3 text-center text-sm text-muted-foreground">
        <Link to="/" className="font-medium text-primary hover:underline">
          Back to home
        </Link>
      </p>
    </AuthPageShell>
  );
}
