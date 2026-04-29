const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export const PASSWORD_MIN_LENGTH = 8;

export function isValidEmail(value: string): boolean {
  return EMAIL_RE.test(value.trim());
}

export function isValidPasswordLength(value: string): boolean {
  return value.length >= PASSWORD_MIN_LENGTH;
}

export const USERNAME_MIN_LENGTH = 2;

export function isNonEmptyUsername(value: string): boolean {
  const t = value.trim();
  return t.length >= USERNAME_MIN_LENGTH;
}

export function passwordsMatch(a: string, b: string): boolean {
  return a === b;
}
