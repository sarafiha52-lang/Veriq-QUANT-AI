import { NextRequest, NextResponse } from "next/server";
import { buildBackendHeaders, getBackendConfig, verifySameOrigin } from "@/lib/bff";

export const dynamic = "force-dynamic";

export async function GET(
  request: NextRequest,
  context: { params: Promise<{ id: string }> }
) {
  try {
    const { id } = await context.params;
    const { backendUrl } = getBackendConfig();
    const response = await fetch(`${backendUrl}/api/v1/history/${encodeURIComponent(id)}`, {
      method: "GET",
      headers: buildBackendHeaders(request, false),
      cache: "no-store",
    });

    const data = await response.json().catch(() => ({}));
    return NextResponse.json(data, { status: response.status });
  } catch {
    return NextResponse.json({ detail: "History service unavailable." }, { status: 503 });
  }
}

export async function DELETE(
  request: NextRequest,
  context: { params: Promise<{ id: string }> }
) {
  if (!verifySameOrigin(request)) {
    return NextResponse.json({ detail: "Forbidden: Cross-origin CSRF check failed." }, { status: 403 });
  }
  try {
    const { id } = await context.params;
    const { backendUrl } = getBackendConfig();
    const response = await fetch(`${backendUrl}/api/v1/history/${encodeURIComponent(id)}`, {
      method: "DELETE",
      headers: buildBackendHeaders(request, false),
    });

    const data = await response.json().catch(() => ({}));
    return NextResponse.json(data, { status: response.status });
  } catch {
    return NextResponse.json({ detail: "History service unavailable." }, { status: 503 });
  }
}
