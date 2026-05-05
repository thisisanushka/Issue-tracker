import type React from "react";

/**
 * Scans a plain-text string for http/https URLs and returns a React node
 * where each URL is an interactive anchor tag. Non-URL segments are returned
 * as plain strings. Handles consecutive URLs and URLs at string boundaries.
 *
 * Designed for comment body rendering — no markdown, no XSS risk since we
 * only ever produce <a> elements with href set to the matched URL literal.
 *
 * @param text - Raw comment body text
 * @returns React node: plain string when no URLs are found, or a fragment
 *          interleaving plain text and <a> elements
 */
export function renderWithLinks(text: string): React.ReactNode {
  // Matches http/https URLs; stops at whitespace and common delimiters.
  const URL_REGEX = /https?:\/\/[^\s<>"{}|\\^[\]`]+/g;

  const parts: React.ReactNode[] = [];
  let cursor = 0;

  let match: RegExpExecArray | null = URL_REGEX.exec(text);

  while (match !== null) {
    // Append any plain text that precedes this URL.
    if (match.index > cursor) {
      parts.push(text.slice(cursor, match.index));
    }

    const url = match[0];

    parts.push(
      <a
        key={match.index}
        href={url}
        target="_blank"
        rel="noopener noreferrer"
        className="text-sky-600 underline hover:text-sky-700 dark:text-sky-400 dark:hover:text-sky-300 break-all"
      >
        {url}
      </a>,
    );

    cursor = match.index + url.length;

    // Move to next match (Biome-safe)
    match = URL_REGEX.exec(text);
  }

  // Append any remaining plain text after the last URL.
  if (cursor < text.length) {
    parts.push(text.slice(cursor));
  }

  // Return a bare string when no URLs were found (avoids unnecessary fragment).
  if (parts.length === 1 && typeof parts[0] === "string") {
    return parts[0];
  }

  return <>{parts}</>;
}
