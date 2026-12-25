const { Readable } = require("node:stream");
const { pipeline } = require("node:stream/promises");

const GRAPH_ASSET = "https://github.com/camelsoftt-bykus/dijital-sinek-beyni/releases/download/banc-expanded-v888-165k-preview/banc-expanded-v888.npz?v=b738abf716c03cc2effc15913f4a7f4682b59e91a2fce50be9bad847cf42da3e";

module.exports = async function handler(req, res) {
  try {
    const upstream = await fetch(GRAPH_ASSET, {
      headers: { "User-Agent": "DijitalSinekBeyni/1.0" }
    });

    if (!upstream.ok) {
      res.status(502).send("Graph asset unavailable (" + upstream.status + ")");
      return;
    }

    res.setHeader("Content-Type", "application/octet-stream");
    const contentLength = upstream.headers.get("content-length");
    if (contentLength) res.setHeader("Content-Length", contentLength);
    res.setHeader(
      "Cache-Control",
      "public, max-age=60, s-maxage=300, stale-while-revalidate=600"
    );
    res.statusCode = 200;

    if (!upstream.body) {
      res.end();
      return;
    }

    // Stream the large NPZ file through the function instead of buffering it.
    // Vercel's 4.5 MB non-streamed response limit does not apply to streamed responses.
    await pipeline(Readable.fromWeb(upstream.body), res);
  } catch (error) {
    if (!res.headersSent) {
      res.status(502).send("Graph proxy failed: " + String(error && error.message || error));
    } else {
      res.destroy(error);
    }
  }
};
