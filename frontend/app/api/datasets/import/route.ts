import { NextRequest, NextResponse } from "next/server";
import {
  buildBackendHeaders,
  getBackendConfig,
  verifySameOrigin,
} from "@/lib/bff";

export const dynamic = "force-dynamic";

const ALLOWED_BENCHMARKS = [
  "faceforensics_pp",
  "celeb_df_v2",
  "dfdc",
  "genimage",
];

export async function POST(request: NextRequest) {
  try {
    if (!verifySameOrigin(request)) {
      return NextResponse.json(
        { detail: "Cross-origin request rejected." },
        { status: 403 }
      );
    }

    const contentLength = Number(request.headers.get("content-length") || 0);
    if (contentLength > 16 * 1024) {
      return NextResponse.json(
        { detail: "Request payload too large." },
        { status: 413 }
      );
    }

    const body: unknown = await request.json().catch(() => null);

    if (!body || typeof body !== "object" || Array.isArray(body)) {
      return NextResponse.json(
        { detail: "Invalid request payload." },
        { status: 422 }
      );
    }

    const data = body as Record<string, unknown>;

    if (
      typeof data.source_directory !== "string" ||
      !data.source_directory.trim() ||
      typeof data.dataset_name !== "string" ||
      !/^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$/.test(data.dataset_name) ||
      data.dataset_name === "." ||
      data.dataset_name === ".."
    ) {
      return NextResponse.json(
        { detail: "Invalid source directory or dataset name." },
        { status: 422 }
      );
    }

    if (
      data.benchmark_key !== undefined &&
      !ALLOWED_BENCHMARKS.includes(String(data.benchmark_key))
    ) {
      return NextResponse.json(
        { detail: "Unsupported benchmark key." },
        { status: 422 }
      );
    }

    const ratios = [
      data.train_ratio ?? 0.70,
      data.val_ratio ?? 0.15,
      data.test_ratio ?? 0.15,
    ];

    if (
      ratios.some((value) => typeof value !== "number" || !Number.isFinite(value)) ||
      Math.abs((ratios as number[]).reduce((a, b) => a + b, 0) - 1) > 0.000001
    ) {
      return NextResponse.json(
        { detail: "Dataset split ratios must be numeric and sum to 1.0." },
        { status: 422 }
      );
    }

    const { backendUrl } = getBackendConfig();

    const response = await fetch(
      `${backendUrl}/api/v1/datasets/import`,
      {
        method: "POST",
        headers: buildBackendHeaders(request),
        body: JSON.stringify(data),
        signal: AbortSignal.timeout(60000),
      }
    );

    const result = await response.json().catch(() => ({
      detail: "Backend returned an invalid response.",
    }));

    return NextResponse.json(result, { status: response.status });
  } catch (error: unknown) {
    if (
      error instanceof Error &&
      (error.name === "TimeoutError" || error.name === "AbortError")
    ) {
      return NextResponse.json(
        { detail: "Dataset ingestion timed out." },
        { status: 504 }
      );
    }

    console.error("Dataset ingestion proxy failed:", error);

    return NextResponse.json(
      { detail: "Dataset ingestion service is unavailable." },
      { status: 502 }
    );
  }
}
