import { NextRequest, NextResponse } from "next/server";
import {
  buildBackendHeaders,
  getBackendConfig,
  USER_TOKEN_COOKIE,
  verifySameOrigin,
} from "@/lib/bff";

export const dynamic = "force-dynamic";

export async function GET(request: NextRequest) {
  try {
    const { backendUrl } = getBackendConfig();
    const response = await fetch(`${backendUrl}/api/v1/auth/me`, {
      method: "GET",
      headers: buildBackendHeaders(request, false),
      cache: "no-store",
    });

    const data = await response.json().catch(() => ({}));
    return NextResponse.json(data, { status: response.status });
  } catch {
    return NextResponse.json({ detail: "Authentication service unavailable." }, { status: 503 });
  }
}

export async function DELETE(request: NextRequest) {
  if (!verifySameOrigin(request)) {
    return NextResponse.json({ detail: "Forbidden: Cross-origin CSRF check failed." }, { status: 403 });
  }

  try {
    const { backendUrl } = getBackendConfig();
    const headers = buildBackendHeaders(request, false);
    if (headers["X-User-Token"]) {
      await fetch(`${backendUrl}/api/v1/auth/logout`, {
        method: "POST",
        headers,
      }).catch(() => {});
    }
  } catch {
    // Always clear cookie even if backend revocation request fails
  }

  const res = NextResponse.json({ logged_out: true }, { status: 200 });
  res.cookies.delete(USER_TOKEN_COOKIE);
  return res;
}
