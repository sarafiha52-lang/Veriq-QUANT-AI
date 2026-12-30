import { NextRequest, NextResponse } from "next/server";
import { getBackendConfig, verifySameOrigin } from "@/lib/bff";

export const dynamic = "force-dynamic";

/** Server-side authenticated polling proxy for asynchronous analysis jobs. */
export async function GET(request: NextRequest) {
  if (!verifySameOrigin(request)) {
    return NextResponse.json({ detail: "Forbidden: Cross-origin CSRF check failed." }, { status: 403 });
  }

  const jobId = request.nextUrl.searchParams.get("job_id") || "";
  if (!/^[a-f0-9]{32}$/i.test(jobId)) {
    return NextResponse.json({ detail: "A valid analysis job_id is required." }, { status: 400 });
  }

  try {
    const { backendUrl, apiKey } = getBackendConfig();
    const response = await fetch(
      `${backendUrl}/api/v1/analyze/jobs/${encodeURIComponent(jobId)}`,
      {
        method: "GET",
        headers: { "X-API-Key": apiKey, "bypass-tunnel-reminder": "true" },
        cache: "no-store",
        signal: AbortSignal.timeout(10000),
      }
    );
    const data = await response.json().catch(() => ({}));
    return NextResponse.json(data, { status: response.status });
  } catch (error: any) {
    const timedOut = error?.name === "TimeoutError" || error?.name === "AbortError";
    return NextResponse.json(
      { detail: timedOut ? "Analysis status check timed out. Retry shortly." : "Unable to reach analysis backend." },
      { status: timedOut ? 504 : 502 }
    );
  }
}
