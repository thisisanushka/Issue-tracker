import { type FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Button } from "../components/Button";
import { FormError } from "../components/FormError";
import { InputField } from "../components/InputField";
import { useAuth } from "../hooks/useAuth";
import { getAppName } from "../lib/env";
import { parseRegisterApiErrors } from "../utils/registerApiErrors";
import {
  isNonEmptyUsername,
  isValidEmail,
  isValidPasswordLength,
  PASSWORD_MIN_LENGTH,
  passwordsMatch,
  USERNAME_MIN_LENGTH,
} from "../utils/validation";

export function Register() {
  const navigate = useNavigate();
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
      navigate("/dashboard", { replace: true });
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

  return (
    <div className="flex min-h-[calc(100vh-4rem)] items-center justify-center px-4 py-12">
      <div className="w-full max-w-md rounded-2xl border border-zinc-200 bg-white p-8 shadow-lg dark:border-zinc-700 dark:bg-zinc-900">
        <div className="mb-8 text-center">
          <h1 className="text-2xl font-bold text-zinc-900 dark:text-zinc-50">{getAppName()}</h1>
          <p className="mt-2 text-sm text-zinc-600 dark:text-zinc-400">Create your account</p>
        </div>

        <FormError message={apiFormError} />

        <form className="mt-6 flex flex-col gap-5" onSubmit={handleSubmit} noValidate>
          <InputField
            label="Email"
            name="email"
            type="email"
            autoComplete="email"
            autoFocus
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

        <p className="mt-8 text-center text-sm text-zinc-600 dark:text-zinc-400">
          Already have an account?{" "}
          <Link to="/login" className="font-medium text-sky-700 hover:underline dark:text-sky-300">
            Sign in
          </Link>
        </p>
        <p className="mt-3 text-center text-sm text-zinc-600 dark:text-zinc-400">
          <Link to="/" className="font-medium text-sky-700 hover:underline dark:text-sky-300">
            Back to home
          </Link>
        </p>
      </div>
    </div>
  );
}
