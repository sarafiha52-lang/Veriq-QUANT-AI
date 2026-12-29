import { NextRequest, NextResponse } from "next/server";
import { getBackendConfig, verifySameOrigin } from "@/lib/bff";

export const dynamic = "force-dynamic";
export const maxDuration = 60;
const MAX_UPLOAD_BYTES = 20 * 1024 * 1024; // 20 MB

/**
 * BFF Server-Side Proxy for Quantum Media Analysis.
 * Keeps backend privileged API keys strictly isolated within the server environment.
 * The browser client never touches or observes privileged secrets.
 */
export async function POST(request: NextRequest) {
  if (!verifySameOrigin(request)) {
    return NextResponse.json({ detail: "Forbidden: Cross-origin CSRF check failed." }, { status: 403 });
  }

  try {
    // 1. Ingress Request Size Guard
    const contentLength = Number(request.headers.get("content-length") || "0");
    if (contentLength > MAX_UPLOAD_BYTES) {
      return NextResponse.json(
        { detail: "Payload Too Large: Maximum allowed file size is 20 MB." },
        { status: 413 }
      );
    }

    // 2. Content-Type Check
    const contentType = request.headers.get("content-type") || "";
    if (!contentType.includes("multipart/form-data")) {
      return NextResponse.json(
        { detail: "Unsupported Media Type: Expected multipart/form-data with 'file' field." },
        { status: 415 }
      );
    }

    let formData: FormData;
    try {
      formData = await request.formData();
    } catch {
      return NextResponse.json(
        { detail: "Malformed form data: Failed to parse multipart body." },
        { status: 400 }
      );
    }

    // 3. Verify file field presence
    const file = formData.get("file");
    if (!file) {
      return NextResponse.json(
        { detail: "Missing required form-data field: 'file'." },
        { status: 422 }
      );
    }

    // Privileged server-side environment variables (NEVER prefixed with NEXT_PUBLIC_)
    const { backendUrl, apiKey } = getBackendConfig();

    // Forward original client IP for backend rate-limiting
    const clientIp =
      request.headers.get("x-forwarded-for") ||
      request.headers.get("x-real-ip") ||
      "127.0.0.1";

    const userToken = request.cookies.get("qv_user_token")?.value;
    const forwardHeaders: Record<string, string> = {
      "X-API-Key": apiKey,
      "X-Forwarded-For": clientIp,
      "bypass-tunnel-reminder": "true",
    };
    if (userToken) {
      forwardHeaders["X-User-Token"] = userToken;
    }

    // Queue multipart upload with FastAPI; poll the job separately so no serverless request waits for inference
    const response = await fetch(`${backendUrl}/api/v1/analyze/jobs`, {
      method: "POST",
      headers: forwardHeaders,
      body: formData,
      signal: AbortSignal.timeout(25000),
    });

    const data = await response.json().catch(() => ({}));
    return NextResponse.json(data, { status: response.status });
  } catch (error: any) {
    if (error?.name === "TimeoutError") {
      return NextResponse.json(
        { detail: "Gateway Timeout: Analysis exceeded processing window." },
        { status: 504 }
      );
    }
    return NextResponse.json(
      {
        detail: "Internal BFF Proxy Error: Unable to communicate with analysis backend service.",
      },
      { status: 502 }
    );
  }
}
