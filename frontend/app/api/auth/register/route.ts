import { NextRequest, NextResponse } from "next/server";
import {
  AUTH_COOKIE_OPTIONS,
  buildBackendHeaders,
  getBackendConfig,
  USER_TOKEN_COOKIE,
  verifySameOrigin,
} from "@/lib/bff";

export const dynamic = "force-dynamic";

export async function POST(request: NextRequest) {
  if (!verifySameOrigin(request)) {
    return NextResponse.json({ detail: "Forbidden: Cross-origin CSRF check failed." }, { status: 403 });
  }

  try {
    const body = await request.json().catch(() => null);
    if (!body || typeof body.email !== "string" || typeof body.password !== "string") {
      return NextResponse.json({ detail: "Email and password are required." }, { status: 422 });
    }

    const { backendUrl } = getBackendConfig();
    const response = await fetch(`${backendUrl}/api/v1/auth/register`, {
      method: "POST",
      headers: buildBackendHeaders(request),
      body: JSON.stringify({
        email: body.email,
        password: body.password,
        full_name: typeof body.full_name === "string" ? body.full_name : "",
      }),
    });

    const data = await response.json().catch(() => ({}));
    const res = NextResponse.json(
      response.ok ? { user: data.user } : data,
      { status: response.status }
    );

    if (response.ok && data.access_token) {
      res.cookies.set(USER_TOKEN_COOKIE, data.access_token, AUTH_COOKIE_OPTIONS);
    }
    return res;
  } catch {
    return NextResponse.json({ detail: "Registration service unavailable." }, { status: 503 });
  }
}
