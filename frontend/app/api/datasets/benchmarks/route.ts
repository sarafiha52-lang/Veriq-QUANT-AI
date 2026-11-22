import { NextRequest, NextResponse } from "next/server";
import { getBackendConfig } from "@/lib/bff";

export const dynamic = "force-dynamic";

export async function GET(request: NextRequest) {
  try {
    const { backendUrl, apiKey } = getBackendConfig();

    const response = await fetch(`${backendUrl}/api/v1/datasets/benchmarks/registry`, {
      method: "GET",
      headers: {
        "X-API-Key": apiKey,
        "bypass-tunnel-reminder": "true",
      },
      signal: AbortSignal.timeout(10000),
    });

    const data = await response.json().catch(() => ({}));
    return NextResponse.json(data, { status: response.status });
  } catch (error: any) {
    if (error?.name === "TimeoutError") {
      return NextResponse.json(
        { detail: "Gateway Timeout: Benchmark registry query timed out." },
        { status: 504 }
      );
    }
    console.error("Benchmarks Registry Proxy Error:", error);
    return NextResponse.json(
      { detail: "Internal BFF Proxy Error: Unable to retrieve benchmark registry." },
      { status: 502 }
    );
  }
}
