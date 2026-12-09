// dhowpartners.com/start is the "Start a project" form from the Dhow workspace app
// (workspace.dhowpartners.com/start). Serving it from here keeps the address on dhowpartners.com.
//
// A plain rewrite in vercel.json would hide the visitor from the workspace: Vercel drops the
// country header and replaces the IP with its own. So this passes both on in our own headers.
// The workspace uses them only to pick the currency it shows and for its spam limit.
// The page's files (/_next/...) are plain rewrites in vercel.json.

export const config = { matcher: ["/start", "/start/:path*"], runtime: "edge" };

const WORKSPACE = "https://workspace.dhowpartners.com";

export default function middleware(request) {
  const url = new URL(request.url);
  const destination = new URL(url.pathname + url.search, WORKSPACE);

  const headers = new Headers(request.headers);
  // Never pass on values a visitor sent in themselves.
  headers.delete("x-dhow-client-country");
  headers.delete("x-dhow-client-ip");
  const country = (request.headers.get("x-vercel-ip-country") || "").toUpperCase();
  const ip = (request.headers.get("x-real-ip") || (request.headers.get("x-forwarded-for") || "").split(",")[0] || "").trim();
  if (/^[A-Z]{2}$/.test(country)) headers.set("x-dhow-client-country", country);
  if (ip) headers.set("x-dhow-client-ip", ip);

  return rewrite(destination, headers);
}

// The same as rewrite() from @vercel/functions (v3.12), copied here so the site needs no package.json.
function rewrite(destination, requestHeaders) {
  const headers = new Headers({ "x-middleware-rewrite": String(destination) });
  const keys = [];
  for (const [key, value] of requestHeaders) {
    headers.set("x-middleware-request-" + key, value);
    keys.push(key);
  }
  headers.set("x-middleware-override-headers", keys.join(","));
  return new Response(null, { headers });
}
