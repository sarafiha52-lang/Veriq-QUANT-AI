import { NextRequest, NextResponse } from "next/server";
import { buildBackendHeaders, getBackendConfig } from "@/lib/bff";

export const dynamic = "force-dynamic";

export async function GET(request: NextRequest) {
  try {
    const { backendUrl } = getBackendConfig();
    const limitParam = request.nextUrl.searchParams.get("limit");
    const limit = limitParam && /^\d+$/.test(limitParam) ? limitParam : "50";

    const response = await fetch(`${backendUrl}/api/v1/history?limit=${limit}`, {
      method: "GET",
      headers: buildBackendHeaders(request, false),
      cache: "no-store",
    });

    const data = await response.json().catch(() => ({}));
    return NextResponse.json(data, { status: response.status });
  } catch {
    return NextResponse.json({ detail: "History service unavailable." }, { status: 503 });
  }
}
