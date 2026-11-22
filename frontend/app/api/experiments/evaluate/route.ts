import { NextRequest, NextResponse } from "next/server";
import { getBackendConfig, buildBackendHeaders, verifySameOrigin } from "@/lib/bff";

export const dynamic = "force-dynamic";

export async function POST(request: NextRequest) {
  if (!verifySameOrigin(request)) return NextResponse.json({ detail: "Invalid request origin." }, { status: 403 });
  try {
    const { searchParams } = new URL(request.url);
    const dsName = searchParams.get("dataset_name") || "qv_synthetic_benchmark";
    const dsVer = searchParams.get("dataset_version") || "1.0.0";
    const title = searchParams.get("title") || "Supervised Media Forensics Experiment";

    const { backendUrl } = getBackendConfig();

    const queryUrl = `${backendUrl}/api/v1/experiments/evaluate?dataset_name=${encodeURIComponent(
      dsName
    )}&dataset_version=${encodeURIComponent(dsVer)}&title=${encodeURIComponent(title)}&export_markdown=true`;

    const response = await fetch(queryUrl, {
      method: "POST",
      headers: buildBackendHeaders(request, false),
      signal: AbortSignal.timeout(45000),
    });

    const data = await response.json().catch(() => ({}));
    return NextResponse.json(data, { status: response.status });
  } catch (error: any) {
    if (error?.name === "TimeoutError") {
      return NextResponse.json(
        { detail: "Gateway Timeout: Experiment evaluation timed out." },
        { status: 504 }
      );
    }
    console.error("Experiment Evaluation Proxy Error:", error);
    return NextResponse.json(
      { detail: "Internal BFF Proxy Error: Experiment evaluation failed." },
      { status: 502 }
    );
  }
}
