const GRAPH_ASSET = "https://github.com/camelsoftt-bykus/dijital-sinek-beyni/releases/download/banc-expanded-v888-preview/banc-expanded-v888.npz?v=d21cdd69ac848973578349d18bc04d6013f46db3d3b50d42b3970ab79d1bf2cb";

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
