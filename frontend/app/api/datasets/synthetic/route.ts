import { NextRequest, NextResponse } from "next/server";
import { getBackendConfig, buildBackendHeaders, verifySameOrigin } from "@/lib/bff";

export const dynamic = "force-dynamic";

export async function POST(request: NextRequest) {
  if (!verifySameOrigin(request)) return NextResponse.json({ detail: "Invalid request origin." }, { status: 403 });
  try {
    const { searchParams } = new URL(request.url);
    const samplesParam = searchParams.get("samples_per_class") || "12";
    const seedParam = searchParams.get("seed") || "42";
    const samples = parseInt(samplesParam, 10);
    const seed = parseInt(seedParam, 10);

    if (isNaN(samples) || samples < 4 || samples > 60 || isNaN(seed)) {
      return NextResponse.json(
        { detail: "Invalid query parameters: samples_per_class must be an integer between 4 and 60, seed must be an integer." },
        { status: 422 }
      );
    }

    const { backendUrl } = getBackendConfig();

    const response = await fetch(
      `${backendUrl}/api/v1/datasets/synthetic/generate?samples_per_class=${samples}&seed=${seed}`,
      {
        method: "POST",
        headers: buildBackendHeaders(request, false),
        signal: AbortSignal.timeout(30000),
      }
    );

    const data = await response.json().catch(() => ({}));
    return NextResponse.json(data, { status: response.status });
  } catch (error: any) {
    if (error?.name === "TimeoutError") {
      return NextResponse.json(
        { detail: "Gateway Timeout: Synthetic benchmark generation timed out." },
        { status: 504 }
      );
    }
    console.error("Synthetic Generation Proxy Error:", error);
    return NextResponse.json(
      { detail: "Internal BFF Proxy Error: Synthetic benchmark generation failed." },
      { status: 502 }
    );
  }
}
