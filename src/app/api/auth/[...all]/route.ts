import { NextRequest } from "next/server";
import { toNextJsHandler } from "better-auth/next-js";
import { getAuth } from "@/server/auth";

export async function GET(req: NextRequest) {
  return toNextJsHandler(await getAuth()).GET(req);
}

export async function POST(req: NextRequest) {
  return toNextJsHandler(await getAuth()).POST(req);
}
