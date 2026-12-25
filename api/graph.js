const GRAPH_ASSET = "https://github.com/camelsoftt-bykus/dijital-sinek-beyni/releases/download/banc-expanded-v888-preview/banc-expanded-v888.npz?v=6ff5636d0c7b3d3d561f144e5edb0385e5b7c7f0";

module.exports = async function handler(req, res) {
  try {
    const upstream = await fetch(GRAPH_ASSET, {
      headers: { "User-Agent": "DijitalSinekBeyni/1.0" }
    });

    if (!upstream.ok) {
      res.status(502).send("Graph asset unavailable (" + upstream.status + ")");
      return;
    }

    const bytes = Buffer.from(await upstream.arrayBuffer());
    res.setHeader("Content-Type", "application/octet-stream");
    res.setHeader("Content-Length", String(bytes.length));
    res.setHeader(
      "Cache-Control",
      "public, max-age=60, s-maxage=300, stale-while-revalidate=600"
    );
    res.status(200).end(bytes);
  } catch (error) {
    res.status(502).send("Graph proxy failed: " + String(error && error.message || error));
  }
};
