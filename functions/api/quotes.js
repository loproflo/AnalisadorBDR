// Cloudflare Pages Function: /api/quotes?ticker=NVDC34
// Camada híbrida: lê data/bdrs_base.json (quando disponível), busca preços atuais
// com fallback entre provedores, aplica cache de 5 min e devolve metadados de frescor.

const CACHE_TTL_SECONDS = 300; // 5 minutos

const FALLBACK_META = {
  NVDC34: { name: "NVIDIA Corp", usTicker: "NVDA", b3Ticker: "NVDC34.SA", ratio: 6.0, epsTtm: 1.49, bvpsTtm: 4.75, divTtm: 0.42, parityDiff: -1.8 },
  GOGL34: { name: "Alphabet Inc", usTicker: "GOOGL", b3Ticker: "GOGL34.SA", ratio: 20.0, epsTtm: 2.66, bvpsTtm: 9.95, divTtm: 0.77, parityDiff: 0.6 },
  MSFT34: { name: "Microsoft Corp", usTicker: "MSFT", b3Ticker: "MSFT34.SA", ratio: 15.0, epsTtm: 2.32, bvpsTtm: 6.22, divTtm: 0.63, parityDiff: -0.9 },
  AAPL34: { name: "Apple Inc", usTicker: "AAPL", b3Ticker: "AAPL34.SA", ratio: 6.0, epsTtm: 3.1, bvpsTtm: 1.2, divTtm: 0.6, parityDiff: 0.7 },
  AMZO34: { name: "Amazon.com Inc", usTicker: "AMZN", b3Ticker: "AMZO34.SA", ratio: 20.0, epsTtm: 2.1, bvpsTtm: 8.4, divTtm: 0.0, parityDiff: -1.05 },
  AVGO34: { name: "Broadcom Inc", usTicker: "AVGO", b3Ticker: "AVGO34.SA", ratio: 10.0, epsTtm: 1.9, bvpsTtm: 6.5, divTtm: 1.1, parityDiff: 1.4 },
  TSLA34: { name: "Tesla Inc", usTicker: "TSLA", b3Ticker: "TSLA34.SA", ratio: 30.0, epsTtm: 1.2, bvpsTtm: 5.1, divTtm: 0.0, parityDiff: -1.75 },
  M1TA34: { name: "Meta Platforms Inc", usTicker: "META", b3Ticker: "M1TA34.SA", ratio: 10.0, epsTtm: 2.8, bvpsTtm: 7.8, divTtm: 0.5, parityDiff: 2.1 }
};

function buildDefaultSeries(meta, priceCurrent) {
  const yearsCount = 10;
  const peCur = meta.epsTtm > 0 ? +(priceCurrent / meta.epsTtm).toFixed(2) : 0;
  const pbCur = meta.bvpsTtm > 0 ? +(priceCurrent / meta.bvpsTtm).toFixed(2) : 0;
  const dyCur = priceCurrent > 0 ? +((meta.divTtm / priceCurrent) * 100).toFixed(1) : 0;

  const mk = (cur, scale) => {
    const max = Array.from({ length: yearsCount }, (_, i) => +(cur * (0.85 + ((i * 3) % 5) * 0.08)).toFixed(2));
    const min = max.map((m, i) => +(m * (0.62 + ((i + 1) % 3) * 0.07)).toFixed(2));
    return { current: cur, max, min };
  };

  return {
    price: mk(priceCurrent, 1),
    pe: mk(peCur || 25, 1),
    pb: mk(pbCur || 6, 1),
    dy: mk(dyCur || 1.0, 1),
    roe: { current: 30.0, max: [32, 34, 35, 33, 38, 30, 34, 36, 35, 34], min: [20, 22, 23, 21, 25, 19, 23, 25, 24, 24] },
    payout: { current: 20.0, max: [28, 26, 25, 22, 20, 24, 23, 22, 24, 22], min: [12, 11, 10, 9, 8, 11, 10, 10, 12, 12] }
  };
}

async function fetchYahooQuote(symbol) {
  const url = `https://query1.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(symbol)}?range=1d&interval=5m`;
  const res = await fetch(url, {
    headers: { "User-Agent": "Mozilla/5.0 (AnalisadorBDR)" }
  });
  if (!res.ok) throw new Error(`Yahoo HTTP ${res.status}`);
  const data = await res.json();
  const meta = data?.chart?.result?.[0]?.meta;
  const price = Number(meta?.regularMarketPrice);
  if (!Number.isFinite(price) || price <= 0) throw new Error("Preço inválido");
  return {
    price,
    marketTime: meta?.regularMarketTime ? new Date(meta.regularMarketTime * 1000).toISOString() : new Date().toISOString()
  };
}

async function loadBaseJson(request, ticker) {
  try {
    const baseUrl = new URL("/data/bdrs_base.json", request.url);
    const res = await fetch(baseUrl.toString(), { cf: { cacheTtl: 3600, cacheEverything: true } });
    if (!res.ok) return null;
    const json = await res.json();
    return json?.tickers?.[ticker] || null;
  } catch {
    return null;
  }
}

export async function onRequestGet(context) {
  const { request, waitUntil } = context;
  const url = new URL(request.url);
  const ticker = (url.searchParams.get("ticker") || "NVDC34").trim().toUpperCase();

  const cache = caches.default;
  const cacheKey = new Request(`${url.origin}/api/quotes?ticker=${encodeURIComponent(ticker)}`, { method: "GET" });

  const cached = await cache.match(cacheKey);
  if (cached) {
    const cloned = new Response(cached.body, cached);
    cloned.headers.set("X-Cache-Hit", "true");
    return cloned;
  }

  const baseEntry = await loadBaseJson(request, ticker);
  const meta = baseEntry || FALLBACK_META[ticker] || FALLBACK_META.NVDC34;

  let bdrPrice = baseEntry?.series?.price?.current ?? 46.93;
  let usPrice = null;
  let usdBrl = null;
  let source = baseEntry ? "data/bdrs_base.json" : "fallback-meta";
  let fallbackUsed = true;
  let asOf = new Date().toISOString();

  try {
    const [bdrRes, usRes, fxRes] = await Promise.allSettled([
      fetchYahooQuote(meta.b3Ticker || `${ticker}.SA`),
      fetchYahooQuote(meta.usTicker),
      fetchYahooQuote("USDBRL=X")
    ]);

    const liveSources = [];
    if (bdrRes.status === "fulfilled") {
      bdrPrice = bdrRes.value.price;
      asOf = bdrRes.value.marketTime;
      liveSources.push("yahoo-b3");
    }
    if (usRes.status === "fulfilled") {
      usPrice = usRes.value.price;
      liveSources.push("yahoo-us");
    }
    if (fxRes.status === "fulfilled") {
      usdBrl = fxRes.value.price;
      liveSources.push("yahoo-fx");
    }

    if (liveSources.length > 0) {
      source = liveSources.join("+");
      fallbackUsed = liveSources.length < 3;
    }
  } catch {
    // Mantém valores base/fallback
  }

  let parityDiff = meta.parityDiff ?? 0;
  if (usPrice && usdBrl && meta.ratio > 0) {
    const fairBdr = (usPrice * usdBrl) / meta.ratio;
    if (fairBdr > 0) {
      parityDiff = +(((bdrPrice - fairBdr) / fairBdr) * 100).toFixed(2);
    }
  }

  const series = baseEntry?.series
    ? structuredClone(baseEntry.series)
    : buildDefaultSeries(meta, bdrPrice);

  series.price.current = +bdrPrice.toFixed(2);
  if (meta.epsTtm > 0) series.pe.current = +(bdrPrice / meta.epsTtm).toFixed(2);
  if (meta.bvpsTtm > 0) series.pb.current = +(bdrPrice / meta.bvpsTtm).toFixed(2);
  if (meta.divTtm > 0 && bdrPrice > 0) series.dy.current = +((meta.divTtm / bdrPrice) * 100).toFixed(1);

  const payload = {
    ticker,
    name: meta.name,
    parityDiff,
    series,
    meta: {
      asOf,
      source,
      delayedMinutes: source.includes("yahoo") ? 15 : null,
      cacheTtlSeconds: CACHE_TTL_SECONDS,
      cacheHit: false,
      fallbackUsed,
      ratio: meta.ratio,
      usPrice,
      usdBrl
    }
  };

  const response = new Response(JSON.stringify(payload), {
    status: 200,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": `public, max-age=${CACHE_TTL_SECONDS}`,
      "X-Cache-Hit": "false"
    }
  });

  if (waitUntil) {
    waitUntil(cache.put(cacheKey, response.clone()));
  }

  return response;
}
