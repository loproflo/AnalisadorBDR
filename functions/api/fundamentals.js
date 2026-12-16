// Cloudflare Pages Function: /api/fundamentals
// Busca balanços trimestrais reais da SEC EDGAR (US GAAP) com cache no edge e retorno estruturado
// Separando companySeries (matriz EUA) de bdrParity (conversão B3) e flag source ('real' | 'fallback').

const SEC_HEADERS = {
  "User-Agent": "AnalisadorBDR/6.0 (contato@analisadorbdr.pages.dev)",
  "Accept": "application/json"
};

const TICKER_OVERRIDES = {
  "BRK.B": "BRK-B"
};

async function getCikForTicker(rawTicker, cache) {
  const ticker = (TICKER_OVERRIDES[rawTicker] || rawTicker || "").toUpperCase().trim();
  if (!ticker) return null;

  const mapCacheReq = new Request("https://internal.analisadorbdr.local/sec-company-tickers-v1");
  let mapData = null;

  if (cache) {
    const cached = await cache.match(mapCacheReq);
    if (cached) {
      mapData = await cached.json();
    }
  }

  if (!mapData) {
    const res = await fetch("https://www.sec.gov/files/company_tickers.json", {
      headers: SEC_HEADERS
    });
    if (!res.ok) return null;
    const rawJson = await res.json();
    mapData = {};
    Object.values(rawJson).forEach(entry => {
      if (entry && entry.ticker && entry.cik_str) {
        mapData[String(entry.ticker).toUpperCase()] = String(entry.cik_str).padStart(10, "0");
      }
    });
    if (cache) {
      await cache.put(
        mapCacheReq,
        new Response(JSON.stringify(mapData), {
          headers: {
            "Content-Type": "application/json",
            "Cache-Control": "public, max-age=604800"
          }
        })
      );
    }
  }

  return mapData[ticker] || null;
}

function extractQuarterlySeries(usGaap, tagNames, scale = 1e6, isFlow = true) {
  if (!usGaap) return [];
  const merged = new Map();

  for (const tag of tagNames) {
    const node = usGaap[tag];
    if (!node || !node.units) continue;
    const unitKey = node.units.USD ? "USD" : (node.units["USD/shares"] ? "USD/shares" : Object.keys(node.units)[0]);
    const items = node.units[unitKey] || [];

    for (const item of items) {
      if (!item || !item.end || typeof item.val !== "number") continue;
      if (!["10-Q", "10-K"].includes(item.form)) continue;

      if (isFlow && item.start) {
        const days = (new Date(item.end) - new Date(item.start)) / 86400000;
        // Apenas períodos trimestrais (~75 a 110 dias)
        if (days < 70 || days > 115) continue;
      }

      const year = item.end.slice(0, 4);
      const month = parseInt(item.end.slice(5, 7), 10);
      const q = Math.ceil(month / 3);
      const key = `${year}-Q${q}`;

      // Prioriza a primeira tag da lista e o filing mais recente (filed)
      const prev = merged.get(key);
      if (!prev || (prev.tag === tag && (item.filed || "") > prev.filed)) {
        merged.set(key, {
          period: key,
          end: item.end,
          val: Number((item.val / scale).toFixed(2)),
          tag,
          filed: item.filed || ""
        });
      }
    }
  }

  return Array.from(merged.values())
    .sort((a, b) => a.end.localeCompare(b.end))
    .slice(-40);
}

export async function onRequestGet(context) {
  const { request } = context;
  const url = new URL(request.url);
  const usTicker = (url.searchParams.get("ticker") || "").toUpperCase().trim();
  const parity = Math.max(1, parseInt(url.searchParams.get("parity") || "1", 10));
  const fx = parseFloat(url.searchParams.get("fx") || "5.94") || 5.94;

  if (!usTicker) {
    return new Response(JSON.stringify({ source: "fallback", error: "Ticker ausente" }), {
      status: 400,
      headers: { "Content-Type": "application/json" }
    });
  }

  const cache = typeof caches !== "undefined" ? caches.default : null;
  const cacheKey = new Request(`https://internal.analisadorbdr.local/fundamentals-v1/${usTicker}`);

  if (cache) {
    const cachedResp = await cache.match(cacheKey);
    if (cachedResp) {
      const payload = await cachedResp.json();
      payload.bdrParity = { parity, fxRef: fx, cached: true };
      return new Response(JSON.stringify(payload), {
        headers: {
          "Content-Type": "application/json",
          "Cache-Control": "public, max-age=86400"
        }
      });
    }
  }

  try {
    const cik = await getCikForTicker(usTicker, cache);
    if (!cik) {
      return new Response(JSON.stringify({
        source: "fallback",
        reason: "CIK não localizado (ativo não-US GAAP ou ADR)",
        usTicker,
        bdrParity: { parity, fxRef: fx }
      }), {
        headers: { "Content-Type": "application/json", "Cache-Control": "public, max-age=86400" }
      });
    }

    const factsRes = await fetch(`https://data.sec.gov/api/xbrl/companyfacts/CIK${cik}.json`, {
      headers: SEC_HEADERS
    });

    if (!factsRes.ok) {
      return new Response(JSON.stringify({
        source: "fallback",
        reason: `SEC HTTP ${factsRes.status}`,
        usTicker,
        bdrParity: { parity, fxRef: fx }
      }), {
        headers: { "Content-Type": "application/json", "Cache-Control": "public, max-age=3600" }
      });
    }

    const facts = await factsRes.json();
    const usGaap = facts?.facts?.["us-gaap"];

    const revenue = extractQuarterlySeries(usGaap, [
      "RevenueFromContractWithCustomerExcludingAssessedTax",
      "Revenues",
      "SalesRevenueNet"
    ], 1e6, true);

    const ebit = extractQuarterlySeries(usGaap, [
      "OperatingIncomeLoss"
    ], 1e6, true);

    const netIncome = extractQuarterlySeries(usGaap, [
      "NetIncomeLoss"
    ], 1e6, true);

    const assets = extractQuarterlySeries(usGaap, [
      "Assets"
    ], 1e6, false);

    const equity = extractQuarterlySeries(usGaap, [
      "StockholdersEquity",
      "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
    ], 1e6, false);

    const dividends = extractQuarterlySeries(usGaap, [
      "PaymentsOfDividendsCommonStock",
      "PaymentsOfDividends"
    ], 1e6, true);

    const hasEnoughRealData = revenue.length >= 4 && netIncome.length >= 4;

    const payload = {
      source: hasEnoughRealData ? "real" : "fallback",
      usTicker,
      cik,
      entityName: facts.entityName || usTicker,
      currency: "USD_MILLIONS",
      companySeries: {
        revenue,
        ebit,
        netIncome,
        assets,
        equity,
        dividends
      },
      bdrParity: {
        parity,
        fxRef: fx,
        note: "Demonstrativos consolidados da matriz em US$ milhões; indicadores por BDR ajustados pela paridade e câmbio."
      },
      updatedAt: new Date().toISOString()
    };

    if (cache && hasEnoughRealData) {
      await cache.put(
        cacheKey,
        new Response(JSON.stringify(payload), {
          headers: {
            "Content-Type": "application/json",
            "Cache-Control": "public, max-age=259200"
          }
        })
      );
    }

    return new Response(JSON.stringify(payload), {
      headers: {
        "Content-Type": "application/json",
        "Cache-Control": "public, max-age=86400"
      }
    });
  } catch (err) {
    return new Response(JSON.stringify({
      source: "fallback",
      reason: String(err?.message || err),
      usTicker,
      bdrParity: { parity, fxRef: fx }
    }), {
      headers: { "Content-Type": "application/json" }
    });
  }
}
