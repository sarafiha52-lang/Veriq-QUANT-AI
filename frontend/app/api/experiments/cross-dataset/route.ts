import { NextRequest, NextResponse } from "next/server";
import { getBackendConfig, buildBackendHeaders, verifySameOrigin } from "@/lib/bff";

export const dynamic = "force-dynamic";

export async function POST(request: NextRequest) {
  if (!verifySameOrigin(request)) return NextResponse.json({ detail: "Invalid request origin." }, { status: 403 });
  try {
    const { searchParams } = new URL(request.url);
    const srcDs = searchParams.get("source_dataset_name") || "qv_synthetic_benchmark";
    const srcVer = searchParams.get("source_dataset_version") || "1.0.0";
    const tgtDs = searchParams.get("target_dataset_name");
    const tgtVer = searchParams.get("target_dataset_version") || "1.0.0";

    if (!tgtDs) {
      return NextResponse.json(
        { detail: "Missing required parameter: 'target_dataset_name'." },
        { status: 422 }
      );
    }

    const { backendUrl } = getBackendConfig();

    const queryUrl = `${backendUrl}/api/v1/experiments/cross-dataset-evaluate?source_dataset_name=${encodeURIComponent(
      srcDs
    )}&source_dataset_version=${encodeURIComponent(srcVer)}&target_dataset_name=${encodeURIComponent(
      tgtDs
    )}&target_dataset_version=${encodeURIComponent(tgtVer)}`;

    const response = await fetch(queryUrl, {
      method: "POST",
      headers: buildBackendHeaders(request, false),
      signal: AbortSignal.timeout(60000),
    });

    const data = await response.json().catch(() => ({}));
    return NextResponse.json(data, { status: response.status });
  } catch (error: any) {
    if (error?.name === "TimeoutError") {
      return NextResponse.json(
        { detail: "Gateway Timeout: Cross-dataset evaluation timed out." },
        { status: 504 }
      );
    }
    console.error("Cross-Dataset Evaluation Proxy Error:", error);
    return NextResponse.json(
      { detail: "Internal BFF Proxy Error: Cross-dataset evaluation failed." },
      { status: 502 }
    );
  }
}
