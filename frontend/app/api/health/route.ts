import { NextResponse } from "next/server";
import { getBackendConfig } from "@/lib/bff";

export const dynamic = "force-dynamic";
export const maxDuration = 20;

/**
 * BFF Server-Side Proxy for System Health & Subsystem Diagnostics.
 */
export async function GET() {
  try {
    const { backendUrl, apiKey } = getBackendConfig();

    const response = await fetch(`${backendUrl}/api/v1/health`, {
      cache: "no-store",
      headers: {
        "X-API-Key": apiKey,
        "bypass-tunnel-reminder": "true",
      },
      signal: AbortSignal.timeout(15000),
    });

    const data = await response.json().catch(() => ({}));
    return NextResponse.json(data, { status: response.status });
  } catch (error: any) {
    return NextResponse.json(
      { status: "offline", error: "Backend service unreachable" },
      { status: 503 }
    );
  }
}
