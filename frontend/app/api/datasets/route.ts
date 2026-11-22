import { NextRequest, NextResponse } from "next/server";
import { getBackendConfig } from "@/lib/bff";

export const dynamic = "force-dynamic";

export async function GET(request: NextRequest) {
  try {
    const { backendUrl, apiKey } = getBackendConfig();

    const clientIp =
      request.headers.get("x-forwarded-for") ||
      request.headers.get("x-real-ip") ||
      "127.0.0.1";

    const response = await fetch(`${backendUrl}/api/v1/datasets`, {
      method: "GET",
      headers: {
        "X-API-Key": apiKey,
        "X-Forwarded-For": clientIp,
        "bypass-tunnel-reminder": "true",
      },
      signal: AbortSignal.timeout(10000),
    });

    const data = await response.json().catch(() => ({}));
    return NextResponse.json(data, { status: response.status });
  } catch (error: any) {
    if (error?.name === "TimeoutError") {
      return NextResponse.json(
        { detail: "Gateway Timeout: Datasets query timed out." },
        { status: 504 }
      );
    }
    console.error("Datasets Proxy Error:", error);
    return NextResponse.json(
      { detail: "Internal BFF Proxy Error: Unable to retrieve datasets." },
      { status: 502 }
    );
  }
}
