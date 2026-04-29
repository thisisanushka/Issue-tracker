import { type FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Button } from "../components/Button";
import { FormError } from "../components/FormError";
import { InputField } from "../components/InputField";
import { OAuthButton } from "../components/OAuthButton";
import { useAuth } from "../hooks/useAuth";
import { getAppName, getGoogleLoginUrl } from "../lib/env";
import { isValidEmail, isValidPasswordLength, PASSWORD_MIN_LENGTH } from "../utils/validation";

export function Login() {
  const navigate = useNavigate();
  const { login, loading, error, clearError } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fieldErrors, setFieldErrors] = useState<{
    email?: string;
    password?: string;
  }>({});

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    clearError();
    const next: { email?: string; password?: string } = {};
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
      navigate("/dashboard", { replace: true });
    } catch {
      // Error message is in the store
    }
  }

  const googleUrl = getGoogleLoginUrl();

  return (
    <div className="flex min-h-[calc(100vh-4rem)] items-center justify-center px-4 py-12">
      <div className="w-full max-w-md rounded-2xl border border-zinc-200 bg-white p-8 shadow-lg dark:border-zinc-700 dark:bg-zinc-900">
        <div className="mb-8 text-center">
          <h1 className="text-2xl font-bold text-zinc-900 dark:text-zinc-50">{getAppName()}</h1>
          <p className="mt-2 text-sm text-zinc-600 dark:text-zinc-400">Sign in to continue</p>
        </div>

        <FormError message={error} />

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
              if (fieldErrors.email) {
                setFieldErrors((f) => ({ ...f, email: undefined }));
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
                setFieldErrors((f) => ({ ...f, password: undefined }));
              }
            }}
            error={fieldErrors.password}
          />

          <Button type="submit" className="w-full" loading={loading}>
            Sign in
          </Button>
        </form>

        <div className="relative my-8">
          <div className="absolute inset-0 flex items-center" aria-hidden>
            <div className="w-full border-t border-zinc-200 dark:border-zinc-700" />
          </div>
          <div className="relative flex justify-center text-xs uppercase">
            <span className="bg-white px-2 text-zinc-500 dark:bg-zinc-900 dark:text-zinc-400">
              Or continue with
            </span>
          </div>
        </div>

        <OAuthButton loginUrl={googleUrl} type="button">
          Continue with Google
        </OAuthButton>

        <p className="mt-6 text-center text-sm text-zinc-600 dark:text-zinc-400">
          Need an account?{" "}
          <Link
            to="/register"
            className="font-medium text-sky-700 hover:underline dark:text-sky-300"
          >
            Create one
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
