import json
import os
import time
from datetime import datetime, timedelta, timezone
import yfinance as yf

# Mapa completo com 100 BDRs -> ticker na bolsa dos EUA (matriz)
BDR_MAP = {
    "NVDC34": {"usTicker": "NVDA", "nome": "NVIDIA Corp", "setor": "Tecnologia / Semicondutores"},
    "AAPL34": {"usTicker": "AAPL", "nome": "Apple Inc", "setor": "Tecnologia"},
    "MSFT34": {"usTicker": "MSFT", "nome": "Microsoft Corp", "setor": "Tecnologia"},
    "GOGL34": {"usTicker": "GOOGL", "nome": "Alphabet Inc", "setor": "Tecnologia / Mídia"},
    "AMZO34": {"usTicker": "AMZN", "nome": "Amazon.com Inc", "setor": "Varejo / Cloud"},
    "M1TA34": {"usTicker": "META", "nome": "Meta Platforms", "setor": "Tecnologia / Mídia"},
    "AVGO34": {"usTicker": "AVGO", "nome": "Broadcom Inc", "setor": "Tecnologia / Semicondutores"},
    "TSLA34": {"usTicker": "TSLA", "nome": "Tesla Inc", "setor": "Automotivo / Energia"},
    "TSMC34": {"usTicker": "TSM", "nome": "TSMC", "setor": "Tecnologia / Semicondutores"},
    "A1MD34": {"usTicker": "AMD", "nome": "Advanced Micro Devices", "setor": "Tecnologia / Semicondutores"},
    "ITLC34": {"usTicker": "INTC", "nome": "Intel Corp", "setor": "Tecnologia / Semicondutores"},
    "QCOM34": {"usTicker": "QCOM", "nome": "Qualcomm Inc", "setor": "Tecnologia / Semicondutores"},
    "TXSA34": {"usTicker": "TXN", "nome": "Texas Instruments", "setor": "Tecnologia / Semicondutores"},
    "A1MT34": {"usTicker": "AMAT", "nome": "Applied Materials", "setor": "Tecnologia / Semicondutores"},
    "L1RC34": {"usTicker": "LRCX", "nome": "Lam Research", "setor": "Tecnologia / Semicondutores"},
    "ASML34": {"usTicker": "ASML", "nome": "ASML Holding", "setor": "Tecnologia / Semicondutores"},
    "MUTC34": {"usTicker": "MU", "nome": "Micron Technology", "setor": "Tecnologia / Semicondutores"},
    "ADBE34": {"usTicker": "ADBE", "nome": "Adobe Inc", "setor": "Tecnologia / Software"},
    "ORCL34": {"usTicker": "ORCL", "nome": "Oracle Corp", "setor": "Tecnologia / Software"},
    "SSFO34": {"usTicker": "CRM", "nome": "Salesforce Inc", "setor": "Tecnologia / Software"},
    "IBMB34": {"usTicker": "IBM", "nome": "IBM Corp", "setor": "Tecnologia"},
    "CSCO34": {"usTicker": "CSCO", "nome": "Cisco Systems", "setor": "Tecnologia / Redes"},
    "N1OW34": {"usTicker": "NOW", "nome": "ServiceNow Inc", "setor": "Tecnologia / Software"},
    "I1NT34": {"usTicker": "INTU", "nome": "Intuit Inc", "setor": "Tecnologia / Software"},
    "S1NP34": {"usTicker": "SNPS", "nome": "Synopsys Inc", "setor": "Tecnologia / Software"},
    "P2AN34": {"usTicker": "PANW", "nome": "Palo Alto Networks", "setor": "Tecnologia / Cibersegurança"},
    "C2RW34": {"usTicker": "CRWD", "nome": "CrowdStrike Holdings", "setor": "Tecnologia / Cibersegurança"},
    "P1LT34": {"usTicker": "PLTR", "nome": "Palantir Technologies", "setor": "Tecnologia / Software"},
    "S1HP34": {"usTicker": "SHOP", "nome": "Shopify Inc", "setor": "Tecnologia / E-commerce"},
    "U1BE34": {"usTicker": "UBER", "nome": "Uber Technologies", "setor": "Tecnologia / Mobilidade"},
    "A1IR34": {"usTicker": "ABNB", "nome": "Airbnb Inc", "setor": "Tecnologia / Turismo"},
    "BKNG34": {"usTicker": "BKNG", "nome": "Booking Holdings", "setor": "Tecnologia / Turismo"},
    "NFLX34": {"usTicker": "NFLX", "nome": "Netflix Inc", "setor": "Mídia / Streaming"},
    "S1PO34": {"usTicker": "SPOT", "nome": "Spotify Technology", "setor": "Mídia / Streaming"},
    "DISB34": {"usTicker": "DIS", "nome": "Walt Disney Co", "setor": "Mídia / Entretenimento"},
    "MELI34": {"usTicker": "MELI", "nome": "MercadoLibre Inc", "setor": "Varejo / E-commerce"},
    "ROXO34": {"usTicker": "NU", "nome": "Nu Holdings", "setor": "Financeiro / Fintech"},
    "XPIN34": {"usTicker": "XP", "nome": "XP Inc", "setor": "Financeiro"},
    "S1TO34": {"usTicker": "STNE", "nome": "StoneCo Ltd", "setor": "Financeiro / Fintech"},
    "P1AG34": {"usTicker": "PAGS", "nome": "PagSeguro Digital", "setor": "Financeiro / Fintech"},
    "BERK34": {"usTicker": "BRK-B", "nome": "Berkshire Hathaway", "setor": "Financeiro / Holding"},
    "JPMC34": {"usTicker": "JPM", "nome": "JPMorgan Chase", "setor": "Financeiro"},
    "BOAC34": {"usTicker": "BAC", "nome": "Bank of America", "setor": "Financeiro"},
    "WFCO34": {"usTicker": "WFC", "nome": "Wells Fargo", "setor": "Financeiro"},
    "CTGP34": {"usTicker": "C", "nome": "Citigroup Inc", "setor": "Financeiro"},
    "GSGI34": {"usTicker": "GS", "nome": "Goldman Sachs", "setor": "Financeiro"},
    "MSBR34": {"usTicker": "MS", "nome": "Morgan Stanley", "setor": "Financeiro"},
    "BLAK34": {"usTicker": "BLK", "nome": "BlackRock Inc", "setor": "Financeiro / Asset"},
    "VISA34": {"usTicker": "V", "nome": "Visa Inc", "setor": "Financeiro / Pagamentos"},
    "MSCD34": {"usTicker": "MA", "nome": "Mastercard Inc", "setor": "Financeiro / Pagamentos"},
    "AXPB34": {"usTicker": "AXP", "nome": "American Express", "setor": "Financeiro / Pagamentos"},
    "PYPL34": {"usTicker": "PYPL", "nome": "PayPal Holdings", "setor": "Financeiro / Pagamentos"},
    "S1PG34": {"usTicker": "SPGI", "nome": "S&P Global Inc", "setor": "Financeiro / Dados"},
    "C1BX34": {"usTicker": "CB", "nome": "Chubb Ltd", "setor": "Financeiro / Seguros"},
    "S1CH34": {"usTicker": "SCHW", "nome": "Charles Schwab", "setor": "Financeiro"},
    "LILY34": {"usTicker": "LLY", "nome": "Eli Lilly and Co", "setor": "Saúde / Farmacêutica"},
    "N1VO34": {"usTicker": "NVO", "nome": "Novo Nordisk", "setor": "Saúde / Farmacêutica"},
    "UNHH34": {"usTicker": "UNH", "nome": "UnitedHealth Group", "setor": "Saúde"},
    "JNJB34": {"usTicker": "JNJ", "nome": "Johnson & Johnson", "setor": "Saúde / Farmacêutica"},
    "ABBV34": {"usTicker": "ABBV", "nome": "AbbVie Inc", "setor": "Saúde / Farmacêutica"},
    "MRCK34": {"usTicker": "MRK", "nome": "Merck & Co", "setor": "Saúde / Farmacêutica"},
    "PFIZ34": {"usTicker": "PFE", "nome": "Pfizer Inc", "setor": "Saúde / Farmacêutica"},
    "TMOS34": {"usTicker": "TMO", "nome": "Thermo Fisher", "setor": "Saúde / Equipamentos"},
    "ABTT34": {"usTicker": "ABT", "nome": "Abbott Laboratories", "setor": "Saúde / Equipamentos"},
    "D1HR34": {"usTicker": "DHR", "nome": "Danaher Corp", "setor": "Saúde / Equipamentos"},
    "AMGN34": {"usTicker": "AMGN", "nome": "Amgen Inc", "setor": "Saúde / Biotecnologia"},
    "I1SR34": {"usTicker": "ISRG", "nome": "Intuitive Surgical", "setor": "Saúde / Equipamentos"},
    "WALM34": {"usTicker": "WMT", "nome": "Walmart Inc", "setor": "Varejo / Consumo Básico"},
    "COWC34": {"usTicker": "COST", "nome": "Costco Wholesale", "setor": "Varejo / Consumo Básico"},
    "HOME34": {"usTicker": "HD", "nome": "Home Depot Inc", "setor": "Varejo / Construção"},
    "COCA34": {"usTicker": "KO", "nome": "Coca-Cola Co", "setor": "Consumo Básico"},
    "PEPB34": {"usTicker": "PEP", "nome": "PepsiCo Inc", "setor": "Consumo Básico"},
    "PGCO34": {"usTicker": "PG", "nome": "Procter & Gamble", "setor": "Consumo Básico"},
    "MCDC34": {"usTicker": "MCD", "nome": "McDonald's Corp", "setor": "Consumo / Restaurantes"},
    "SBUB34": {"usTicker": "SBUX", "nome": "Starbucks Corp", "setor": "Consumo / Restaurantes"},
    "NIKE34": {"usTicker": "NKE", "nome": "Nike Inc", "setor": "Consumo / Vestuário"},
    "COLG34": {"usTicker": "CL", "nome": "Colgate-Palmolive", "setor": "Consumo Básico"},
    "PMBR34": {"usTicker": "PM", "nome": "Philip Morris Intl", "setor": "Consumo Básico"},
    "MDLZ34": {"usTicker": "MDLZ", "nome": "Mondelez Intl", "setor": "Consumo Básico"},
    "TGTB34": {"usTicker": "TGT", "nome": "Target Corp", "setor": "Varejo"},
    "EXXO34": {"usTicker": "XOM", "nome": "Exxon Mobil Corp", "setor": "Energia / Petróleo"},
    "CHVX34": {"usTicker": "CVX", "nome": "Chevron Corp", "setor": "Energia / Petróleo"},
    "C1OP34": {"usTicker": "COP", "nome": "ConocoPhillips", "setor": "Energia / Petróleo"},
    "SLBG34": {"usTicker": "SLB", "nome": "SLB (Schlumberger)", "setor": "Energia / Serviços"},
    "N1EE34": {"usTicker": "NEE", "nome": "NextEra Energy", "setor": "Energia / Utilities"},
    "GEOO34": {"usTicker": "GE", "nome": "GE Aerospace", "setor": "Indústria / Aeroespacial"},
    "CATP34": {"usTicker": "CAT", "nome": "Caterpillar Inc", "setor": "Indústria / Máquinas"},
    "DEEC34": {"usTicker": "DE", "nome": "Deere & Company", "setor": "Indústria / Máquinas"},
    "HONB34": {"usTicker": "HON", "nome": "Honeywell Intl", "setor": "Indústria"},
    "BOEI34": {"usTicker": "BA", "nome": "Boeing Co", "setor": "Indústria / Aeroespacial"},
    "L1MT34": {"usTicker": "LMT", "nome": "Lockheed Martin", "setor": "Indústria / Defesa"},
    "R1TX34": {"usTicker": "RTX", "nome": "RTX Corp", "setor": "Indústria / Defesa"},
    "UPAC34": {"usTicker": "UNP", "nome": "Union Pacific", "setor": "Indústria / Logística"},
    "FDXB34": {"usTicker": "FDX", "nome": "FedEx Corp", "setor": "Indústria / Logística"},
    "UPSS34": {"usTicker": "UPS", "nome": "United Parcel Service", "setor": "Indústria / Logística"},
    "VERZ34": {"usTicker": "VZ", "nome": "Verizon Communications", "setor": "Telecomunicações"},
    "ATTB34": {"usTicker": "T", "nome": "AT&T Inc", "setor": "Telecomunicações"},
    "T1MU34": {"usTicker": "TMUS", "nome": "T-Mobile US", "setor": "Telecomunicações"},
    "CMCS34": {"usTicker": "CMCSA", "nome": "Comcast Corp", "setor": "Mídia / Telecom"},
    "FCXO34": {"usTicker": "FCX", "nome": "Freeport-McMoRan", "setor": "Materiais Básicos"},
}

# Paridade padrão (1 Stock = N BDRs) para ativos com fator conhecido
PARITY_MAP = {
    "NVDC34": 48,
}

# Aliases alternativos no Yahoo Finance (.SA) caso o ticker principal não retorne dados
B3_ALIASES = {
    "I1NT34": ["INTU34.SA", "I1NT34.SA"],
    "P1LT34": ["PLTR34.SA", "P2LT34.SA"],
    "S1HP34": ["S2HO34.SA", "SHOP34.SA"],
    "A1IR34": ["AIRB34.SA", "ABNB34.SA"],
    "XPIN34": ["XPBR31.SA", "XPIN34.SA"],
    "S1TO34": ["STOC31.SA", "STOC34.SA"],
    "P1AG34": ["PAGS34.SA", "P1AG34.SA"],
    "S1PG34": ["S1PG34.SA", "SPGI34.SA"],
    "C1BX34": ["C1BX34.SA", "CHUB34.SA"],
}


def safe_pct(val):
    if val is None:
        return None
    try:
        return round(float(val) * 100, 2)
    except Exception:
        return None


def safe_num(val, dec=2):
    if val is None:
        return None
    try:
        return round(float(val), dec)
    except Exception:
        return None


def load_previous_data(path):
    if not os.path.exists(path):
        return {}, None
    try:
        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        prev_map = {item["ticker"]: item for item in payload.get("bdrs", []) if "ticker" in item}
        prev_fx = payload.get("usdBrl")
        return prev_map, prev_fx
    except Exception as e:
        print(f"[WARN] Não foi possível ler cache anterior ({path}): {e}")
        return {}, None


def fetch_usd_brl(prev_fx=None):
    try:
        fx_hist = yf.Ticker("BRL=X").history(period="5d")
        if not fx_hist.empty:
            return round(float(fx_hist["Close"].iloc[-1]), 4)
    except Exception as e:
        print(f"[WARN] Falha ao obter USD/BRL: {e}")
    return prev_fx


def fetch_bdr_price(bdr_ticker):
    candidates = [f"{bdr_ticker}.SA"] + [
        a for a in B3_ALIASES.get(bdr_ticker, []) if a != f"{bdr_ticker}.SA"
    ]
    for sym in candidates:
        try:
            hist = yf.Ticker(sym).history(period="5d")
            if not hist.empty:
                return round(float(hist["Close"].iloc[-1]), 2), sym, "live"
        except Exception:
            continue
    return None, None, "missing"


def main():
    os.makedirs("data", exist_ok=True)
    out_path = os.path.join("data", "bdrs_data.json")
    prev_map, prev_fx = load_previous_data(out_path)

    # Busca USD/BRL apenas 1 vez por execução (evita 100 chamadas extras)
    usd_brl = fetch_usd_brl(prev_fx=prev_fx)
    print(f"USD/BRL de referência: {usd_brl if usd_brl is not None else 'indisponível'}")

    items = []
    stats = {
        "total": len(BDR_MAP),
        "live_b3": 0,
        "fallback_prev": 0,
        "missing_quote": 0,
        "errors": 0,
    }
    fallback_tickers = []
    missing_tickers = []
    error_tickers = []

    for idx, (bdr_ticker, meta) in enumerate(BDR_MAP.items(), start=1):
        us_tk = meta["usTicker"]
        prev = prev_map.get(bdr_ticker, {})
        print(f"[{idx}/{len(BDR_MAP)}] Atualizando {bdr_ticker} ({us_tk})...")
        try:
            t_us = yf.Ticker(us_tk)
            info = t_us.info or {}

            preco_bdr, quote_sym, quote_status = fetch_bdr_price(bdr_ticker)
            if preco_bdr is not None:
                stats["live_b3"] += 1
            elif prev.get("preco") is not None:
                preco_bdr = prev["preco"]
                quote_sym = prev.get("quoteSymbol")
                quote_status = "fallback_prev"
                stats["fallback_prev"] += 1
                fallback_tickers.append(bdr_ticker)
            else:
                quote_status = "missing"
                stats["missing_quote"] += 1
                missing_tickers.append(bdr_ticker)

            roe = safe_pct(info.get("returnOnEquity"))
            if roe is None:
                roe = prev.get("roe")
            marg_liq = safe_pct(info.get("profitMargins"))
            if marg_liq is None:
                marg_liq = prev.get("margLiq")
            marg_ebit = safe_pct(info.get("operatingMargins"))
            if marg_ebit is None:
                marg_ebit = prev.get("margEbit")
            liq_corr = safe_num(info.get("currentRatio"))
            if liq_corr is None:
                liq_corr = prev.get("liqCorr")
            payout = safe_pct(info.get("payoutRatio"))
            if payout is None:
                payout = prev.get("payout")

            # Padrão Investidor10: separa Dívida Bruta / PL e Dívida Líquida / PL
            div_bruta_pl = (
                safe_num(info.get("debtToEquity") / 100.0)
                if info.get("debtToEquity") is not None
                else prev.get("divBrutaPl", prev.get("divPatr"))
            )
            total_debt = info.get("totalDebt")
            total_cash = info.get("totalCash")
            book_val = info.get("bookValue")
            shares = info.get("sharesOutstanding")
            patr_liq = (book_val * shares) if (book_val and shares) else None
            if total_debt is not None and total_cash is not None and patr_liq and patr_liq > 0:
                div_liq_pl = round((float(total_debt) - float(total_cash)) / float(patr_liq), 2)
            else:
                div_liq_pl = prev.get("divLiqPl")

            net_income = info.get("netIncomeToCommon")
            lucro_12m_bi = (
                round(float(net_income) / 1e9, 2)
                if net_income
                else prev.get("lucro12mBi")
            )

            roic = safe_pct(info.get("returnOnAssets"))
            if roic is None:
                roic = prev.get("roic")

            parity = PARITY_MAP.get(bdr_ticker, prev.get("parity", 1))
            trailing_pe = info.get("trailingPE")
            price_to_book = info.get("priceToBook")
            dy_us = info.get("dividendYield")
            div_rate_us = info.get("dividendRate")

            lpa_ref = (
                round(preco_bdr / trailing_pe, 4)
                if (preco_bdr and trailing_pe and trailing_pe > 0)
                else prev.get("lpaRef")
            )
            vpa_ref = (
                round(preco_bdr / price_to_book, 4)
                if (preco_bdr and price_to_book and price_to_book > 0)
                else prev.get("vpaRef")
            )

            # Proventos/12m (TTM real) por BDR: soma t_us.dividends nos últimos 365 dias convertido por FX e paridade
            now_utc = datetime.now(timezone.utc)
            cutoff_12m = now_utc - timedelta(days=365)

            div_ttm_usd = None
            try:
                divs = t_us.dividends
                if divs is not None and not divs.empty:
                    idx_tz = divs.index.tz_localize("UTC") if divs.index.tz is None else divs.index.tz_convert("UTC")
                    divs_ttm = divs[idx_tz >= cutoff_12m]
                    if not divs_ttm.empty:
                        val = float(divs_ttm.sum())
                        if val >= 0:
                            div_ttm_usd = val
            except Exception:
                div_ttm_usd = None

            div12m_ref = None
            div_source = "estimativa"
            fx_factor = usd_brl if (usd_brl and usd_brl > 0) else None

            if div_ttm_usd is not None and fx_factor and parity > 0:
                candidate_brl = (div_ttm_usd * fx_factor) / parity
                dy_impl_brl = (preco_bdr * float(dy_us)) if (preco_bdr and dy_us is not None and float(dy_us) >= 0) else None

                # Guarda contra anomalias de histórico/split (TTM acima de 2,5x o D/Y implícito)
                if dy_impl_brl and dy_impl_brl > 0 and candidate_brl > dy_impl_brl * 2.5:
                    div12m_ref = round(dy_impl_brl, 4)
                    div_source = "dy_implicito_guard"
                else:
                    div12m_ref = round(candidate_brl, 4)
                    div_source = "ttm_dividends_fx_paridade"
            elif div_rate_us is not None and fx_factor and parity > 0:
                div12m_ref = round((float(div_rate_us) * fx_factor) / parity, 4)
                div_source = "reportado_fx_paridade"
            elif preco_bdr and dy_us is not None and float(dy_us) >= 0:
                div12m_ref = round(preco_bdr * float(dy_us), 4)
                div_source = "dy_implicito"
            elif prev.get("div12mRef") is not None:
                div12m_ref = prev["div12mRef"]
                div_source = "fallback_prev"

            reported_fields = [roe, marg_liq, marg_ebit, liq_corr, payout, div_bruta_pl, lucro_12m_bi]
            reported_count = sum(1 for x in reported_fields if x is not None)
            data_confidence = round(reported_count / len(reported_fields), 2)
            is_estimated = reported_count < 4 or quote_status != "live"

            record = {
                "ticker": bdr_ticker,
                "usTicker": us_tk,
                "nome": meta["nome"],
                "setor": meta["setor"],
                "parity": parity,
                "fxCutoff": usd_brl,
                "quoteStatus": quote_status,
                "quoteSymbol": quote_sym,
                "divCutoffNote": f"Corte 12m/FX ({div_source})",
                "divSource": div_source,
                "isEstimated": is_estimated,
                "dataConfidence": data_confidence,
                "preco": preco_bdr,
                "lpaRef": lpa_ref,
                "vpaRef": vpa_ref,
                "div12mRef": div12m_ref,
                "roe": roe,
                "roic": roic,
                "margLiq": marg_liq,
                "margEbit": marg_ebit,
                "liqCorr": liq_corr,
                "payout": payout,
                "divPatr": div_bruta_pl,
                "divBrutaPl": div_bruta_pl,
                "divLiqPl": div_liq_pl,
                "lucro12mBi": lucro_12m_bi,
            }
            items.append({k: v for k, v in record.items() if v is not None})
        except Exception as e:
            stats["errors"] += 1
            error_tickers.append(bdr_ticker)
            print(f"[ERROR] Erro em {bdr_ticker}: {e}")
            if prev:
                fallback_rec = dict(prev)
                fallback_rec["quoteStatus"] = "fallback_prev"
                fallback_rec["isEstimated"] = True
                items.append(fallback_rec)

        time.sleep(0.15)

    updated_at = datetime.now(timezone.utc).isoformat()
    payload = {
        "updatedAt": updated_at,
        "usdBrl": usd_brl,
        "summary": stats,
        "bdrs": items,
    }

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print("\n===== RESUMO DA ATUALIZAÇÃO =====")
    print(f"Data/Hora (UTC): {updated_at}")
    print(f"USD/BRL usado:   {usd_brl}")
    print(f"Total no mapa:   {stats['total']}")
    print(f"Cotação live B3: {stats['live_b3']}")
    print(f"Fallback cache:  {stats['fallback_prev']}" + (f" -> {', '.join(fallback_tickers)}" if fallback_tickers else ""))
    print(f"Sem cotação:     {stats['missing_quote']}" + (f" -> {', '.join(missing_tickers)}" if missing_tickers else ""))
    print(f"Erros exceção:   {stats['errors']}" + (f" -> {', '.join(error_tickers)}" if error_tickers else ""))
    print(f"Salvo {out_path} com {len(items)} BDRs.")


if __name__ == "__main__":
    main()
