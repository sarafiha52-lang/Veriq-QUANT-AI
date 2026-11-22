import { NextRequest, NextResponse } from "next/server";
import { getBackendConfig } from "@/lib/bff";

export const dynamic = "force-dynamic";

export async function GET(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url);
    const dsName = searchParams.get("dataset_name") || "qv_synthetic_benchmark";
    const dsVer = searchParams.get("dataset_version") || "1.0.0";
    const targetDim = searchParams.get("target_dim") || "4";
    const includeTrainable = searchParams.get("include_trainable_vqc") || "false";

    if (targetDim !== "4" && targetDim !== "8") {
      return NextResponse.json(
        { detail: "Invalid target_dim: must be 4 or 8." },
        { status: 422 }
      );
    }

    const { backendUrl, apiKey } = getBackendConfig();

    const queryUrl = `${backendUrl}/api/v1/experiments/benchmark?dataset_name=${encodeURIComponent(
      dsName
    )}&dataset_version=${encodeURIComponent(dsVer)}&target_dim=${targetDim}&include_trainable_vqc=${includeTrainable}`;

    const response = await fetch(queryUrl, {
      method: "GET",
      headers: {
        "X-API-Key": apiKey,
        "bypass-tunnel-reminder": "true",
      },
      signal: AbortSignal.timeout(60000), // 60s for full 5/6 model benchmark sweep
    });

    const data = await response.json().catch(() => ({}));
    return NextResponse.json(data, { status: response.status });
  } catch (error: any) {
    if (error?.name === "TimeoutError") {
      return NextResponse.json(
        { detail: "Gateway Timeout: Comparative benchmark run timed out." },
        { status: 504 }
      );
    }
    console.error("Benchmark Proxy Error:", error);
    return NextResponse.json(
      { detail: "Internal BFF Proxy Error: Comparative benchmark run failed." },
      { status: 502 }
    );
  }
}
