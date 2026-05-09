import { type FormEvent, useState } from "react";

import { Link, useNavigate, useSearchParams } from "react-router-dom";

import { postResetPassword } from "../api/auth";

import { AuthPageShell } from "../components/auth/AuthPageShell";
import { Button } from "../components/Button";
import { FormError } from "../components/FormError";
import { InputField } from "../components/InputField";

import { getApiErrorMessage } from "../lib/api";

import { isValidPasswordLength, PASSWORD_MIN_LENGTH, passwordsMatch } from "../utils/validation";

/**
 * Reset password page used to complete the password reset flow.
 *
 * Reads the reset token from the URL query params and allows
 * the user to set a new password.
 */
export function ResetPassword() {
  const navigate = useNavigate();

  const [searchParams] = useSearchParams();

  const token = searchParams.get("token");

  const [newPassword, setNewPassword] = useState("");

  const [confirmPassword, setConfirmPassword] = useState("");

  const [loading, setLoading] = useState(false);

  const [formError, setFormError] = useState<string | null>(null);

  const [fieldErrors, setFieldErrors] = useState<{
    newPassword?: string;
    confirmPassword?: string;
  }>({});

  if (!token) {
    return (
      <AuthPageShell subtitle="Invalid link">
        <p className="text-sm text-muted-foreground leading-relaxed">This reset link is invalid.</p>

        <p className="mt-8 text-center text-sm text-muted-foreground">
          <Link to="/forgot-password" className="font-medium text-primary hover:underline">
            Request new link
          </Link>
        </p>
      </AuthPageShell>
    );
  }

  const resetToken = token;

  /**
   * Validate passwords and submit reset request.
   */
  async function handleSubmit(e: FormEvent) {
    e.preventDefault();

    setFormError(null);

    const next: typeof fieldErrors = {};

    if (!isValidPasswordLength(newPassword)) {
      next.newPassword = `Password must be at least ${PASSWORD_MIN_LENGTH} characters.`;
    }

    if (!passwordsMatch(newPassword, confirmPassword)) {
      next.confirmPassword = "Passwords do not match.";
    }

    setFieldErrors(next);

    if (Object.keys(next).length > 0) {
      return;
    }

    setLoading(true);

    try {
      await postResetPassword(resetToken, newPassword);

      navigate("/login", {
        replace: true,
        state: {
          passwordReset: true,
        },
      });
    } catch (err) {
      setFormError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthPageShell subtitle="Choose a new password">
      <FormError message={formError} />

      <form className="mt-6 flex flex-col gap-5 md:mt-0" onSubmit={handleSubmit} noValidate>
        <InputField
          label="New password"
          name="newPassword"
          type="password"
          autoComplete="new-password"
          value={newPassword}
          onChange={(ev) => {
            setNewPassword(ev.target.value);

            if (fieldErrors.newPassword) {
              setFieldErrors((f) => ({
                ...f,
                newPassword: undefined,
              }));
            }
          }}
          error={fieldErrors.newPassword}
        />

        <InputField
          label="Confirm new password"
          name="confirmPassword"
          type="password"
          autoComplete="new-password"
          value={confirmPassword}
          onChange={(ev) => {
            setConfirmPassword(ev.target.value);

            if (fieldErrors.confirmPassword) {
              setFieldErrors((f) => ({
                ...f,
                confirmPassword: undefined,
              }));
            }
          }}
          error={fieldErrors.confirmPassword}
        />

        <Button type="submit" className="w-full" loading={loading}>
          Reset password
        </Button>
      </form>

      <p className="mt-8 text-center text-sm text-muted-foreground">
        <Link to="/login" className="font-medium text-primary hover:underline">
          Back to sign in
        </Link>
      </p>
    </AuthPageShell>
  );
}
