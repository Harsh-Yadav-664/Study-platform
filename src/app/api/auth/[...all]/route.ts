import { NextRequest, NextResponse } from "next/server";
import { toNextJsHandler } from "better-auth/next-js";
import { getAuth } from "@/server/auth";
import { isDatabaseConfigured } from "@/server/db";

function unconfiguredResponse() {
  return NextResponse.json(
    { error: "Auth database or BETTER_AUTH_SECRET is not configured yet." },
    { status: 503 }
  );
}

export async function GET(req: NextRequest) {
  if (!isDatabaseConfigured() || !process.env.BETTER_AUTH_SECRET?.trim()) {
    return unconfiguredResponse();
  }
  return toNextJsHandler(getAuth()).GET(req);
}

export async function POST(req: NextRequest) {
  if (!isDatabaseConfigured() || !process.env.BETTER_AUTH_SECRET?.trim()) {
    return unconfiguredResponse();
  }
  return toNextJsHandler(getAuth()).POST(req);
}
