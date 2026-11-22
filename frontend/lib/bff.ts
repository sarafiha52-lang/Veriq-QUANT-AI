import { NextRequest } from "next/server";

export const USER_TOKEN_COOKIE = "qv_user_token";

export const AUTH_COOKIE_OPTIONS = {
  httpOnly: true,
  sameSite: "lax" as const,
  secure: process.env.NODE_ENV === "production",
  path: "/",
  maxAge: 60 * 60 * 24,
};

export function getBackendConfig() {
  const backendUrl =
    process.env.INTERNAL_BACKEND_URL ||
    process.env.BACKEND_API_URL ||
    process.env.BACKEND_URL;

  const apiKey =
    process.env.QVERITAS_BACKEND_API_KEY ||
    process.env.BACKEND_API_KEY ||
    process.env.API_KEY;

  if (!backendUrl) throw new Error("Backend URL is not configured");
  if (!apiKey) throw new Error("Backend API key is not configured");

  return { backendUrl, apiKey };
}

/**
 * Defense-in-depth CSRF check for cookie-authenticated state-changing BFF routes.
 * When an Origin or Referer header is present on a browser request, verifies its host matches Host.
 */
export function verifySameOrigin(request: NextRequest): boolean {
  const host = request.headers.get("host");
  if (!host) return true;

  const origin = request.headers.get("origin");
  if (origin) {
    try {
      return new URL(origin).host === host;
    } catch {
      return false;
    }
  }

  const referer = request.headers.get("referer");
  if (referer) {
    try {
      return new URL(referer).host === host;
    } catch {
      return false;
    }
  }

  return true;
}

export function buildBackendHeaders(request: NextRequest, includeJsonContentType = true): Record<string, string> {
  const { apiKey } = getBackendConfig();
  const headers: Record<string, string> = {
    "X-API-Key": apiKey,
    "bypass-tunnel-reminder": "true",
  };
  if (includeJsonContentType) {
    headers["Content-Type"] = "application/json";
  }
  const userToken = request.cookies.get(USER_TOKEN_COOKIE)?.value;
  if (userToken) {
    headers["X-User-Token"] = userToken;
  }
  return headers;
}
