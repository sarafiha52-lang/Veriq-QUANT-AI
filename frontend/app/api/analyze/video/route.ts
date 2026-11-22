import { NextRequest, NextResponse } from "next/server";
import { getBackendConfig, verifySameOrigin } from "@/lib/bff";

export const dynamic = "force-dynamic";

const MAX_UPLOAD_BYTES = 50 * 1024 * 1024; // 50 MB for video

export async function POST(request: NextRequest) {
  if (!verifySameOrigin(request)) {
    return NextResponse.json({ detail: "Forbidden: Cross-origin CSRF check failed." }, { status: 403 });
  }

  try {
    const contentLength = Number(request.headers.get("content-length") || "0");
    if (contentLength > MAX_UPLOAD_BYTES) {
      return NextResponse.json(
        { detail: "Payload Too Large: Maximum allowed video size is 50 MB." },
        { status: 413 }
      );
    }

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

    const file = formData.get("file");
    if (!file) {
      return NextResponse.json(
        { detail: "Missing required form-data field: 'file'." },
        { status: 422 }
      );
    }

    const { backendUrl, apiKey } = getBackendConfig();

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

    const response = await fetch(`${backendUrl}/api/v1/analyze/video/temporal`, {
      method: "POST",
      headers: forwardHeaders,
      body: formData,
      signal: AbortSignal.timeout(60000), // 60s for video decoding + sequence inference
    });

    const data = await response.json().catch(() => ({}));
    return NextResponse.json(data, { status: response.status });
  } catch (error: any) {
    if (error?.name === "TimeoutError") {
      return NextResponse.json(
        { detail: "Gateway Timeout: Video temporal analysis exceeded processing window." },
        { status: 504 }
      );
    }
    console.error("Video Forensics BFF Proxy Error:", error);
    return NextResponse.json(
      { detail: "Internal BFF Proxy Error: Unable to communicate with video analysis backend service." },
      { status: 502 }
    );
  }
}
