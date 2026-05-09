import { type FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { AuthPageShell } from "../components/auth/AuthPageShell";
import { Button } from "../components/Button";
import { FormError } from "../components/FormError";
import { InputField } from "../components/InputField";
import { useAuth } from "../hooks/useAuth";
import { useSessionBootstrap } from "../hooks/useSessionBootstrap";
import { parseRegisterApiErrors } from "../utils/registerApiErrors";
import {
  isNonEmptyUsername,
  isValidEmail,
  isValidPasswordLength,
  PASSWORD_MIN_LENGTH,
  passwordsMatch,
  USERNAME_MIN_LENGTH,
} from "../utils/validation";

function hasAuthCookies(): boolean {
  if (typeof document === "undefined") {
    return false;
  }
  const cookie = document.cookie;
  return cookie.includes("access_token=") || cookie.includes("refresh_token=");
}

export function Register() {
  const navigate = useNavigate();
  const { bootstrapping } = useSessionBootstrap({ enabled: hasAuthCookies() });
  const { register, loading, clearError } = useAuth();
  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [apiFormError, setApiFormError] = useState<string | null>(null);
  const [fieldErrors, setFieldErrors] = useState<{
    email?: string;
    username?: string;
    password?: string;
    confirmPassword?: string;
  }>({});

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    clearError();
    setApiFormError(null);
    const next: typeof fieldErrors = {};
    if (!isValidEmail(email)) {
      next.email = "Enter a valid email address.";
    }
    if (!isNonEmptyUsername(username)) {
      next.username = `Username must be at least ${USERNAME_MIN_LENGTH} characters.`;
    }
    if (!isValidPasswordLength(password)) {
      next.password = `Password must be at least ${PASSWORD_MIN_LENGTH} characters.`;
    }
    if (!passwordsMatch(password, confirmPassword)) {
      next.confirmPassword = "Passwords do not match.";
    }
    setFieldErrors(next);
    if (Object.keys(next).length > 0) {
      return;
    }
    try {
      await register(email.trim(), password, username.trim());
      navigate("/home", { replace: true });
    } catch (err) {
      clearError();
      const { fields, form } = parseRegisterApiErrors(err);
      setFieldErrors((prev) => ({ ...prev, ...fields }));
      if (form) {
        setApiFormError(form);
      }
    }
  }

  function clearApiHints() {
    clearError();
    setApiFormError(null);
  }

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
    <AuthPageShell subtitle="Create your account">
      <div className="mb-8 hidden text-center md:block">
        <h2 className="text-xl font-semibold tracking-tight text-foreground">Create account</h2>
        <p className="mt-1 text-sm text-muted-foreground">
          Fill in the fields below to get started
        </p>
      </div>

      <FormError message={apiFormError} />

      <form className="mt-6 flex flex-col gap-5 md:mt-0" onSubmit={handleSubmit} noValidate>
        <InputField
          label="Email"
          name="email"
          type="email"
          autoComplete="email"
          value={email}
          onChange={(ev) => {
            setEmail(ev.target.value);
            clearApiHints();
            if (fieldErrors.email) {
              setFieldErrors((f) => ({ ...f, email: undefined }));
            }
          }}
          error={fieldErrors.email}
        />
        <InputField
          label="Username"
          name="username"
          type="text"
          autoComplete="username"
          value={username}
          onChange={(ev) => {
            setUsername(ev.target.value);
            clearApiHints();
            if (fieldErrors.username) {
              setFieldErrors((f) => ({ ...f, username: undefined }));
            }
          }}
          error={fieldErrors.username}
        />
        <InputField
          label="Password"
          name="password"
          type="password"
          autoComplete="new-password"
          value={password}
          onChange={(ev) => {
            setPassword(ev.target.value);
            clearApiHints();
            if (fieldErrors.password) {
              setFieldErrors((f) => ({ ...f, password: undefined }));
            }
          }}
          error={fieldErrors.password}
        />
        <InputField
          label="Confirm password"
          name="confirmPassword"
          type="password"
          autoComplete="new-password"
          value={confirmPassword}
          onChange={(ev) => {
            setConfirmPassword(ev.target.value);
            clearApiHints();
            if (fieldErrors.confirmPassword) {
              setFieldErrors((f) => ({ ...f, confirmPassword: undefined }));
            }
          }}
          error={fieldErrors.confirmPassword}
        />

        <Button type="submit" className="w-full" loading={loading}>
          Create account
        </Button>
      </form>

      <p className="mt-8 text-center text-sm text-muted-foreground">
        Already have an account?{" "}
        <Link to="/login" className="font-medium text-primary hover:underline">
          Sign in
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
