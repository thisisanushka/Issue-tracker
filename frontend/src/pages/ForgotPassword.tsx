import { type FormEvent, useState } from "react";
import { Link } from "react-router-dom";

import { postForgotPassword } from "../api/auth";
import { AuthPageShell } from "../components/auth/AuthPageShell";
import { Button } from "../components/Button";
import { FormError } from "../components/FormError";
import { InputField } from "../components/InputField";
import { getApiErrorMessage } from "../lib/api";
import { isValidEmail } from "../utils/validation";

/**
 * Forgot password page used to initiate the password reset flow.
 *
 * Accepts the user's email address and triggers the backend
 * forgot-password API endpoint.
 */
export function ForgotPassword() {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);

  const [submitted, setSubmitted] = useState(false);

  const [formError, setFormError] = useState<string | null>(null);

  const [fieldError, setFieldError] = useState<string | undefined>(undefined);

  /**
   * Validate email and request password reset link.
   */
  async function handleSubmit(e: FormEvent) {
    e.preventDefault();

    setFormError(null);

    if (!isValidEmail(email)) {
      setFieldError("Enter a valid email address.");

      return;
    }

    setLoading(true);

    try {
      await postForgotPassword(email.trim());

      setSubmitted(true);
    } catch (err) {
      setFormError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  if (submitted) {
    return (
      <AuthPageShell subtitle="Check your inbox">
        <p className="text-sm text-muted-foreground leading-relaxed">
          If an account with that email exists, we have sent a password reset link.
        </p>

        <p className="mt-8 text-center text-sm text-muted-foreground">
          <Link to="/login" className="font-medium text-primary hover:underline">
            Back to sign in
          </Link>
        </p>
      </AuthPageShell>
    );
  }

  return (
    <AuthPageShell subtitle="Reset your password">
      <FormError message={formError} />

      <form className="mt-6 flex flex-col gap-5 md:mt-0" onSubmit={handleSubmit} noValidate>
        <InputField
          label="Email"
          name="email"
          type="email"
          autoComplete="email"
          value={email}
          onChange={(ev) => {
            setEmail(ev.target.value);

            if (fieldError) {
              setFieldError(undefined);
            }
          }}
          error={fieldError}
        />

        <Button type="submit" className="w-full" loading={loading}>
          Send reset link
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
