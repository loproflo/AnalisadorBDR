import json
import os
import time
from datetime import datetime, timezone
import yfinance as yf

# Mapa completo com 100 BDRs -> ticker na bolsa dos EUA (matriz)
BDR_MAP = {
    "NVDC34": {
        "usTicker": "NVDA",
        "nome": "NVIDIA Corp",
        "setor": "Tecnologia / Semicondutores"
    },
    "AAPL34": {
        "usTicker": "AAPL",
        "nome": "Apple Inc",
        "setor": "Tecnologia"
    },
    "MSFT34": {
        "usTicker": "MSFT",
        "nome": "Microsoft Corp",
        "setor": "Tecnologia"
    },
    "GOGL34": {
        "usTicker": "GOOGL",
        "nome": "Alphabet Inc",
        "setor": "Tecnologia / Mídia"
    },
    "AMZO34": {
        "usTicker": "AMZN",
        "nome": "Amazon.com Inc",
        "setor": "Varejo / Cloud"
    },
    "M1TA34": {
        "usTicker": "META",
        "nome": "Meta Platforms",
        "setor": "Tecnologia / Mídia"
    },
    "AVGO34": {
        "usTicker": "AVGO",
        "nome": "Broadcom Inc",
        "setor": "Tecnologia / Semicondutores"
    },
    "TSLA34": {
        "usTicker": "TSLA",
        "nome": "Tesla Inc",
        "setor": "Automotivo / Energia"
    },
    "TSMC34": {
        "usTicker": "TSM",
        "nome": "TSMC",
        "setor": "Tecnologia / Semicondutores"
    },
    "A1MD34": {
        "usTicker": "AMD",
        "nome": "Advanced Micro Devices",
        "setor": "Tecnologia / Semicondutores"
    },
    "ITLC34": {
        "usTicker": "INTC",
        "nome": "Intel Corp",
        "setor": "Tecnologia / Semicondutores"
    },
    "QCOM34": {
        "usTicker": "QCOM",
        "nome": "Qualcomm Inc",
        "setor": "Tecnologia / Semicondutores"
    },
    "TXSA34": {
        "usTicker": "TXN",
        "nome": "Texas Instruments",
        "setor": "Tecnologia / Semicondutores"
    },
    "A1MT34": {
        "usTicker": "AMAT",
        "nome": "Applied Materials",
        "setor": "Tecnologia / Semicondutores"
    },
    "L1RC34": {
        "usTicker": "LRCX",
        "nome": "Lam Research",
        "setor": "Tecnologia / Semicondutores"
    },
    "ASML34": {
        "usTicker": "ASML",
        "nome": "ASML Holding",
        "setor": "Tecnologia / Semicondutores"
    },
    "MUTC34": {
        "usTicker": "MU",
        "nome": "Micron Technology",
        "setor": "Tecnologia / Semicondutores"
    },
    "ADBE34": {
        "usTicker": "ADBE",
        "nome": "Adobe Inc",
        "setor": "Tecnologia / Software"
    },
    "ORCL34": {
        "usTicker": "ORCL",
        "nome": "Oracle Corp",
        "setor": "Tecnologia / Software"
    },
    "SSFO34": {
        "usTicker": "CRM",
        "nome": "Salesforce Inc",
        "setor": "Tecnologia / Software"
    },
    "IBMB34": {
        "usTicker": "IBM",
        "nome": "IBM Corp",
        "setor": "Tecnologia"
    },
    "CSCO34": {
        "usTicker": "CSCO",
        "nome": "Cisco Systems",
        "setor": "Tecnologia / Redes"
    },
    "N1OW34": {
        "usTicker": "NOW",
        "nome": "ServiceNow Inc",
        "setor": "Tecnologia / Software"
    },
    "I1NT34": {
        "usTicker": "INTU",
        "nome": "Intuit Inc",
        "setor": "Tecnologia / Software"
    },
    "S1NP34": {
        "usTicker": "SNPS",
        "nome": "Synopsys Inc",
        "setor": "Tecnologia / Software"
    },
    "P2AN34": {
        "usTicker": "PANW",
        "nome": "Palo Alto Networks",
        "setor": "Tecnologia / Cibersegurança"
    },
    "C2RW34": {
        "usTicker": "CRWD",
        "nome": "CrowdStrike Holdings",
        "setor": "Tecnologia / Cibersegurança"
    },
    "P1LT34": {
        "usTicker": "PLTR",
        "nome": "Palantir Technologies",
        "setor": "Tecnologia / Software"
    },
    "S1HP34": {
        "usTicker": "SHOP",
        "nome": "Shopify Inc",
        "setor": "Tecnologia / E-commerce"
    },
    "U1BE34": {
        "usTicker": "UBER",
        "nome": "Uber Technologies",
        "setor": "Tecnologia / Mobilidade"
    },
    "A1IR34": {
        "usTicker": "ABNB",
        "nome": "Airbnb Inc",
        "setor": "Tecnologia / Turismo"
    },
    "BKNG34": {
        "usTicker": "BKNG",
        "nome": "Booking Holdings",
        "setor": "Tecnologia / Turismo"
    },
    "NFLX34": {
        "usTicker": "NFLX",
        "nome": "Netflix Inc",
        "setor": "Mídia / Streaming"
    },
    "S1PO34": {
        "usTicker": "SPOT",
        "nome": "Spotify Technology",
        "setor": "Mídia / Streaming"
    },
    "DISB34": {
        "usTicker": "DIS",
        "nome": "Walt Disney Co",
        "setor": "Mídia / Entretenimento"
    },
    "MELI34": {
        "usTicker": "MELI",
        "nome": "MercadoLibre Inc",
        "setor": "Varejo / E-commerce"
    },
    "ROXO34": {
        "usTicker": "NU",
        "nome": "Nu Holdings",
        "setor": "Financeiro / Fintech"
    },
    "XPIN34": {
        "usTicker": "XP",
        "nome": "XP Inc",
        "setor": "Financeiro"
    },
    "S1TO34": {
        "usTicker": "STNE",
        "nome": "StoneCo Ltd",
        "setor": "Financeiro / Fintech"
    },
    "P1AG34": {
        "usTicker": "PAGS",
        "nome": "PagSeguro Digital",
        "setor": "Financeiro / Fintech"
    },
    "BERK34": {
        "usTicker": "BRK-B",
        "nome": "Berkshire Hathaway",
        "setor": "Financeiro / Holding"
    },
    "JPMC34": {
        "usTicker": "JPM",
        "nome": "JPMorgan Chase",
        "setor": "Financeiro"
    },
    "BOAC34": {
        "usTicker": "BAC",
        "nome": "Bank of America",
        "setor": "Financeiro"
    },
    "WFCO34": {
        "usTicker": "WFC",
        "nome": "Wells Fargo",
        "setor": "Financeiro"
    },
    "CTGP34": {
        "usTicker": "C",
        "nome": "Citigroup Inc",
        "setor": "Financeiro"
    },
    "GSGI34": {
        "usTicker": "GS",
        "nome": "Goldman Sachs",
        "setor": "Financeiro"
    },
    "MSBR34": {
        "usTicker": "MS",
        "nome": "Morgan Stanley",
        "setor": "Financeiro"
    },
    "BLAK34": {
        "usTicker": "BLK",
        "nome": "BlackRock Inc",
        "setor": "Financeiro / Asset"
    },
    "VISA34": {
        "usTicker": "V",
        "nome": "Visa Inc",
        "setor": "Financeiro / Pagamentos"
    },
    "MSCD34": {
        "usTicker": "MA",
        "nome": "Mastercard Inc",
        "setor": "Financeiro / Pagamentos"
    },
    "AXPB34": {
        "usTicker": "AXP",
        "nome": "American Express",
        "setor": "Financeiro / Pagamentos"
    },
    "PYPL34": {
        "usTicker": "PYPL",
        "nome": "PayPal Holdings",
        "setor": "Financeiro / Pagamentos"
    },
    "S1PG34": {
        "usTicker": "SPGI",
        "nome": "S&P Global Inc",
        "setor": "Financeiro / Dados"
    },
    "C1BX34": {
        "usTicker": "CB",
        "nome": "Chubb Ltd",
        "setor": "Financeiro / Seguros"
    },
    "S1CH34": {
        "usTicker": "SCHW",
        "nome": "Charles Schwab",
        "setor": "Financeiro"
    },
    "LILY34": {
        "usTicker": "LLY",
        "nome": "Eli Lilly and Co",
        "setor": "Saúde / Farmacêutica"
    },
    "N1VO34": {
        "usTicker": "NVO",
        "nome": "Novo Nordisk",
        "setor": "Saúde / Farmacêutica"
    },
    "UNHH34": {
        "usTicker": "UNH",
        "nome": "UnitedHealth Group",
        "setor": "Saúde"
    },
    "JNJB34": {
        "usTicker": "JNJ",
        "nome": "Johnson & Johnson",
        "setor": "Saúde / Farmacêutica"
    },
    "ABBV34": {
        "usTicker": "ABBV",
        "nome": "AbbVie Inc",
        "setor": "Saúde / Farmacêutica"
    },
    "MRCK34": {
        "usTicker": "MRK",
        "nome": "Merck & Co",
        "setor": "Saúde / Farmacêutica"
    },
    "PFIZ34": {
        "usTicker": "PFE",
        "nome": "Pfizer Inc",
        "setor": "Saúde / Farmacêutica"
    },
    "TMOS34": {
        "usTicker": "TMO",
        "nome": "Thermo Fisher",
        "setor": "Saúde / Equipamentos"
    },
    "ABTT34": {
        "usTicker": "ABT",
        "nome": "Abbott Laboratories",
        "setor": "Saúde / Equipamentos"
    },
    "D1HR34": {
        "usTicker": "DHR",
        "nome": "Danaher Corp",
        "setor": "Saúde / Equipamentos"
    },
    "AMGN34": {
        "usTicker": "AMGN",
        "nome": "Amgen Inc",
        "setor": "Saúde / Biotecnologia"
    },
    "I1SR34": {
        "usTicker": "ISRG",
        "nome": "Intuitive Surgical",
        "setor": "Saúde / Equipamentos"
    },
    "WALM34": {
        "usTicker": "WMT",
        "nome": "Walmart Inc",
        "setor": "Varejo / Consumo Básico"
    },
    "COWC34": {
        "usTicker": "COST",
        "nome": "Costco Wholesale",
        "setor": "Varejo / Consumo Básico"
    },
    "HOME34": {
        "usTicker": "HD",
        "nome": "Home Depot Inc",
        "setor": "Varejo / Construção"
    },
    "COCA34": {
        "usTicker": "KO",
        "nome": "Coca-Cola Co",
        "setor": "Consumo Básico"
    },
    "PEPB34": {
        "usTicker": "PEP",
        "nome": "PepsiCo Inc",
        "setor": "Consumo Básico"
    },
    "PGCO34": {
        "usTicker": "PG",
        "nome": "Procter & Gamble",
        "setor": "Consumo Básico"
    },
    "MCDC34": {
        "usTicker": "MCD",
        "nome": "McDonald's Corp",
        "setor": "Consumo / Restaurantes"
    },
    "SBUB34": {
        "usTicker": "SBUX",
        "nome": "Starbucks Corp",
        "setor": "Consumo / Restaurantes"
    },
    "NIKE34": {
        "usTicker": "NKE",
        "nome": "Nike Inc",
        "setor": "Consumo / Vestuário"
    },
    "COLG34": {
        "usTicker": "CL",
        "nome": "Colgate-Palmolive",
        "setor": "Consumo Básico"
    },
    "PMBR34": {
        "usTicker": "PM",
        "nome": "Philip Morris Intl",
        "setor": "Consumo Básico"
    },
    "MDLZ34": {
        "usTicker": "MDLZ",
        "nome": "Mondelez Intl",
        "setor": "Consumo Básico"
    },
    "TGTB34": {
        "usTicker": "TGT",
        "nome": "Target Corp",
        "setor": "Varejo"
    },
    "EXXO34": {
        "usTicker": "XOM",
        "nome": "Exxon Mobil Corp",
        "setor": "Energia / Petróleo"
    },
    "CHVX34": {
        "usTicker": "CVX",
        "nome": "Chevron Corp",
        "setor": "Energia / Petróleo"
    },
    "C1OP34": {
        "usTicker": "COP",
        "nome": "ConocoPhillips",
        "setor": "Energia / Petróleo"
    },
    "SLBG34": {
        "usTicker": "SLB",
        "nome": "SLB (Schlumberger)",
        "setor": "Energia / Serviços"
    },
    "N1EE34": {
        "usTicker": "NEE",
        "nome": "NextEra Energy",
        "setor": "Energia / Utilities"
    },
    "GEOO34": {
        "usTicker": "GE",
        "nome": "GE Aerospace",
        "setor": "Indústria / Aeroespacial"
    },
    "CATP34": {
        "usTicker": "CAT",
        "nome": "Caterpillar Inc",
        "setor": "Indústria / Máquinas"
    },
    "DEEC34": {
        "usTicker": "DE",
        "nome": "Deere & Company",
        "setor": "Indústria / Máquinas"
    },
    "HONB34": {
        "usTicker": "HON",
        "nome": "Honeywell Intl",
        "setor": "Indústria"
    },
    "BOEI34": {
        "usTicker": "BA",
        "nome": "Boeing Co",
        "setor": "Indústria / Aeroespacial"
    },
    "L1MT34": {
        "usTicker": "LMT",
        "nome": "Lockheed Martin",
        "setor": "Indústria / Defesa"
    },
    "R1TX34": {
        "usTicker": "RTX",
        "nome": "RTX Corp",
        "setor": "Indústria / Defesa"
    },
    "UPAC34": {
        "usTicker": "UNP",
        "nome": "Union Pacific",
        "setor": "Indústria / Logística"
    },
    "FDXB34": {
        "usTicker": "FDX",
        "nome": "FedEx Corp",
        "setor": "Indústria / Logística"
    },
    "UPSS34": {
        "usTicker": "UPS",
        "nome": "United Parcel Service",
        "setor": "Indústria / Logística"
    },
    "VERZ34": {
        "usTicker": "VZ",
        "nome": "Verizon Communications",
        "setor": "Telecomunicações"
    },
    "ATTB34": {
        "usTicker": "T",
        "nome": "AT&T Inc",
        "setor": "Telecomunicações"
    },
    "T1MU34": {
        "usTicker": "TMUS",
        "nome": "T-Mobile US",
        "setor": "Telecomunicações"
    },
    "CMCS34": {
        "usTicker": "CMCSA",
        "nome": "Comcast Corp",
        "setor": "Mídia / Telecom"
    },
    "FCXO34": {
        "usTicker": "FCX",
        "nome": "Freeport-McMoRan",
        "setor": "Materiais Básicos"
    }
}

# Paridade padrão (1 Stock = N BDRs) para ativos com fator conhecido
PARITY_MAP = {
    "NVDC34": 48,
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

def main():
    os.makedirs("data", exist_ok=True)
    items = []

    for idx, (bdr_ticker, meta) in enumerate(BDR_MAP.items(), start=1):
        us_tk = meta["usTicker"]
        print(f"[{idx}/{len(BDR_MAP)}] Atualizando {bdr_ticker} ({us_tk})...")
        try:
            t_us = yf.Ticker(us_tk)
            info = t_us.info or {}

            preco_bdr = None
            try:
                t_b3 = yf.Ticker(f"{bdr_ticker}.SA")
                hist = t_b3.history(period="5d")
                if not hist.empty:
                    preco_bdr = round(float(hist["Close"].iloc[-1]), 2)
            except Exception:
                pass

            roe = safe_pct(info.get("returnOnEquity"))
            marg_liq = safe_pct(info.get("profitMargins"))
            marg_ebit = safe_pct(info.get("operatingMargins"))
            liq_corr = safe_num(info.get("currentRatio"))
            payout = safe_pct(info.get("payoutRatio"))
            # Padrão Investidor10: separa Dívida Bruta / PL e Dívida Líquida / PL
            div_bruta_pl = safe_num(info.get("debtToEquity") / 100.0) if info.get("debtToEquity") is not None else None
            total_debt = info.get("totalDebt")
            total_cash = info.get("totalCash")
            book_val = info.get("bookValue")
            shares = info.get("sharesOutstanding")
            patr_liq = (book_val * shares) if (book_val and shares) else None
            if total_debt is not None and total_cash is not None and patr_liq and patr_liq > 0:
                div_liq_pl = round((float(total_debt) - float(total_cash)) / float(patr_liq), 2)
            else:
                div_liq_pl = None
            div_patr = div_bruta_pl
            net_income = info.get("netIncomeToCommon")
            lucro_12m_bi = round(float(net_income) / 1e9, 2) if net_income else None

            parity = PARITY_MAP.get(bdr_ticker, 1)
            trailing_pe = info.get("trailingPE")
            price_to_book = info.get("priceToBook")
            dy_us = info.get("dividendYield")
            div_rate_us = info.get("dividendRate")

            # FX USD/BRL via yfinance para rastrear corte cambial nos proventos
            usd_brl = None
            try:
                fx_hist = yf.Ticker("BRL=X").history(period="5d")
                if not fx_hist.empty:
                    usd_brl = round(float(fx_hist["Close"].iloc[-1]), 4)
            except Exception:
                pass

            lpa_ref = round(preco_bdr / trailing_pe, 4) if (preco_bdr and trailing_pe and trailing_pe > 0) else None
            vpa_ref = round(preco_bdr / price_to_book, 4) if (preco_bdr and price_to_book and price_to_book > 0) else None

            # Proventos/12m por BDR: prioriza dividendRate US convertido por paridade e câmbio; fallback por DY
            div12m_ref = None
            div_source = "estimativa"
            if div_rate_us is not None and parity > 0:
                fx_factor = usd_brl if usd_brl else 1.0
                div12m_ref = round((float(div_rate_us) * fx_factor) / parity, 4)
                div_source = "reportado_fx_paridade" if usd_brl else "paridade_sem_fx"
            elif preco_bdr and dy_us is not None:
                div12m_ref = round(preco_bdr * float(dy_us), 4)
                div_source = "dy_implicito"

            reported_fields = [roe, marg_liq, marg_ebit, liq_corr, payout, div_bruta_pl, lucro_12m_bi]
            reported_count = sum(1 for x in reported_fields if x is not None)
            data_confidence = round(reported_count / len(reported_fields), 2)
            is_estimated = reported_count < 4

            record = {
                "ticker": bdr_ticker,
                "usTicker": us_tk,
                "nome": meta["nome"],
                "setor": meta["setor"],
                "parity": parity,
                "fxCutoff": usd_brl,
                "divCutoffNote": f"Corte 12m/FX ({div_source})",
                "isEstimated": is_estimated,
                "dataConfidence": data_confidence,
                "preco": preco_bdr,
                "lpaRef": lpa_ref,
                "vpaRef": vpa_ref,
                "div12mRef": div12m_ref,
                "roe": roe,
                "roic": safe_pct(info.get("returnOnAssets")),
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
            print(f"Erro em {bdr_ticker}: {e}")

        time.sleep(0.15)

    payload = {
        "updatedAt": datetime.now(timezone.utc).isoformat(),
        "bdrs": items,
    }

    out_path = os.path.join("data", "bdrs_data.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"Salvo {out_path} com {len(items)} BDRs.")

if __name__ == "__main__":
    main()
