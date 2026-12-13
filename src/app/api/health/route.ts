import { getClient } from "@/db/client";

export const dynamic = "force-dynamic";

/**
 * GET /api/health — for the Docker healthcheck: 200 when the app can reach the database, 503 otherwise.
 * Not part of the public API specification.
 */
export async function GET() {
  try {
    const sql = getClient();
    if (!sql) {
      throw new Error("DATABASE_URL is not set");
    }
    await sql`SELECT 1`;
    return Response.json({ ok: true });
  } catch {
    return Response.json({ ok: false }, { status: 503 });
  }
}
