const TOKEN_RE = /^[A-Za-z0-9_-]{16,64}$/;
const MAX_BYTES = 64_000;

function corsHeaders(request) {
  const origin = request.headers.get("Origin") || "*";
  return {
    "access-control-allow-origin": origin,
    "access-control-allow-methods": "GET, PUT, OPTIONS",
    "access-control-allow-headers": "content-type",
    "vary": "Origin",
  };
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const match = url.pathname.match(/^\/api\/save\/([^/]+)$/);

    if (match) {
      if (request.method === "OPTIONS") {
        return new Response(null, { status: 204, headers: corsHeaders(request) });
      }

      const token = match[1];
      if (!TOKEN_RE.test(token)) {
        return new Response("Invalid token", {
          status: 400,
          headers: corsHeaders(request),
        });
      }

      const key = `save:${token}`;
      const baseHeaders = {
        ...corsHeaders(request),
        "cache-control": "no-store",
      };

      if (request.method === "GET") {
        const raw = await env.SAVES.get(key);
        return new Response(raw ?? "null", {
          status: 200,
          headers: { ...baseHeaders, "content-type": "application/json" },
        });
      }

      if (request.method === "PUT") {
        const body = await request.text();
        if (body.length > MAX_BYTES) {
          return new Response("Payload too large", {
            status: 413,
            headers: baseHeaders,
          });
        }

        let parsed;
        try {
          parsed = JSON.parse(body);
        } catch {
          return new Response("Invalid JSON", {
            status: 400,
            headers: baseHeaders,
          });
        }

        const record = {
          state: parsed,
          updatedAt: Date.now(),
        };
        await env.SAVES.put(key, JSON.stringify(record));

        return new Response(JSON.stringify({ ok: true, updatedAt: record.updatedAt }), {
          status: 200,
          headers: { ...baseHeaders, "content-type": "application/json" },
        });
      }

      return new Response("Method not allowed", {
        status: 405,
        headers: baseHeaders,
      });
    }

    return env.ASSETS.fetch(request);
  },
};