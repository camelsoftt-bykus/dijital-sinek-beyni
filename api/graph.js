const RELEASE = "https://github.com/camelsoftt-bykus/dijital-sinek-beyni/releases/download/banc-expanded-v888-preview/";

module.exports = async function handler(req, res) {
  const part = Number(req.query && req.query.part);
  if (!Number.isInteger(part) || part < 0 || part > 7) {
    res.status(400).send("Invalid graph part");
    return;
  }

  try {
    const url = RELEASE + "banc-expanded-v888.part" + part;
    const upstream = await fetch(url, {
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
      "public, max-age=3600, s-maxage=86400, stale-while-revalidate=604800"
    );
    res.status(200).end(bytes);
  } catch (error) {
    res.status(502).send("Graph proxy failed: " + String(error && error.message || error));
  }
};
