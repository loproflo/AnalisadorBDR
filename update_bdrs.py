import json
import os
import time
from datetime import datetime, timedelta, timezone
import yfinance as yf

# Mapa completo com 100 BDRs -> ticker na bolsa dos EUA (matriz)
BDR_MAP = {
    "NVDC34": {"usTicker": "NVDA", "nome": "NVIDIA CORPORATION", "setor": "Tecnologia / Semicondutores e IA"},
    "GOGL34": {"usTicker": "GOOGL", "nome": "ALPHABET INC.", "setor": "Tecnologia / Busca, Ads e Cloud"},
    "TSMC34": {"usTicker": "TSM", "nome": "TAIWAN SEMICONDUCTOR (TSMC)", "setor": "Tecnologia / Fundição Semicondutores"},
    "M1TA34": {"usTicker": "META", "nome": "META PLATFORMS INC.", "setor": "Tecnologia / Redes Sociais e Ads"},
    "BERK34": {"usTicker": "BRK-B", "nome": "BERKSHIRE HATHAWAY INC.", "setor": "Holding / Seguros, Energia e Invest."},
    "JPMC34": {"usTicker": "JPM", "nome": "JPMORGAN CHASE & CO.", "setor": "Financeiro / Banco Global"},
    "ASML34": {"usTicker": "ASML", "nome": "ASML HOLDING N.V.", "setor": "Tecnologia / Litografia EUV"},
    "MSFT34": {"usTicker": "MSFT", "nome": "MICROSOFT CORPORATION", "setor": "Tecnologia / Software e Nuvem Azure"},
    "VISA34": {"usTicker": "V", "nome": "VISA INC.", "setor": "Financeiro / Rede de Pagamentos"},
    "QCOM34": {"usTicker": "QCOM", "nome": "QUALCOMM INCORPORATED", "setor": "Tecnologia / Chips Móveis e Edge AI"},
    "AVGO34": {"usTicker": "AVGO", "nome": "BROADCOM INC.", "setor": "Tecnologia / Semicondutores e Software"},
    "MELI34": {"usTicker": "MELI", "nome": "MERCADOLIBRE INC.", "setor": "Consumo / E-commerce e Fintech"},
    "MSCD34": {"usTicker": "MA", "nome": "MASTERCARD INCORPORATED", "setor": "Financeiro / Tecnologia de Pagamentos"},
    "EXXO34": {"usTicker": "XOM", "nome": "EXXON MOBIL CORPORATION", "setor": "Energia / Petróleo e Gás Integrado"},
    "AMZO34": {"usTicker": "AMZN", "nome": "AMAZON.COM INC.", "setor": "Consumo & Cloud / E-commerce e AWS"},
    "UNHH34": {"usTicker": "UNH", "nome": "UNITEDHEALTH GROUP INC.", "setor": "Saúde / Planos de Saúde e Optum"},
    "MUTC34": {"usTicker": "MU", "nome": "MICRON TECHNOLOGY INC.", "setor": "Tecnologia / Memórias DRAM e HBM"},
    "WALM34": {"usTicker": "WMT", "nome": "WALMART INC.", "setor": "Varejo / Supermercados e E-commerce"},
    "AAPL34": {"usTicker": "AAPL", "nome": "APPLE INC.", "setor": "Tecnologia / Hardware e Serviços"},
    "NFLX34": {"usTicker": "NFLX", "nome": "NETFLIX INC.", "setor": "Comunicação / Streaming Global"},
    "COCA34": {"usTicker": "KO", "nome": "THE COCA-COLA COMPANY", "setor": "Consumo Básico / Bebidas Globais"},
    "ORCL34": {"usTicker": "ORCL", "nome": "ORACLE CORPORATION", "setor": "Tecnologia / Banco de Dados e Nuvem"},
    "JNJB34": {"usTicker": "JNJ", "nome": "JOHNSON & JOHNSON", "setor": "Saúde / Farmacêutica e MedTech"},
    "PGCO34": {"usTicker": "PG", "nome": "PROCTER & GAMBLE COMPANY", "setor": "Consumo Básico / Higiene e Limpeza"},
    "LLYB34": {"usTicker": "LLY", "nome": "ELI LILLY AND COMPANY", "setor": "Saúde / Farmacêutica Inovadora"},
    "ADBE34": {"usTicker": "ADBE", "nome": "ADOBE INC.", "setor": "Tecnologia / Software Criativo e Nuvem"},
    "ACNB34": {"usTicker": "ACN", "nome": "ACCENTURE PLC", "setor": "Tecnologia / Consultoria e Serviços TI"},
    "AMGN34": {"usTicker": "AMGN", "nome": "AMGEN INC.", "setor": "Saúde / Biotecnologia"},
    "ABBV34": {"usTicker": "ABBV", "nome": "ABBVIE INC.", "setor": "Saúde / Biofarmacêutica"},
    "CSCO34": {"usTicker": "CSCO", "nome": "CISCO SYSTEMS INC.", "setor": "Tecnologia / Redes e Cibersegurança"},
    "CRM334": {"usTicker": "CRM", "nome": "SALESFORCE INC.", "setor": "Tecnologia / CRM em Nuvem"},
    "TXSA34": {"usTicker": "TXN", "nome": "TEXAS INSTRUMENTS INC.", "setor": "Tecnologia / Semicondutores Analógicos"},
    "DISB34": {"usTicker": "DIS", "nome": "THE WALT DISNEY COMPANY", "setor": "Comunicação / Entretenimento e Parques"},
    "HOME34": {"usTicker": "HD", "nome": "THE HOME DEPOT INC.", "setor": "Varejo / Materiais de Construção"},
    "PEP334": {"usTicker": "PEP", "nome": "PEPSICO INC.", "setor": "Consumo Básico / Bebidas e Alimentos"},
    "TMOS34": {"usTicker": "TMO", "nome": "THERMO FISHER SCIENTIFIC", "setor": "Saúde / Equipamentos Científicos"},
    "ABTT34": {"usTicker": "ABT", "nome": "ABBOTT LABORATORIES", "setor": "Saúde / Diagnósticos e Dispositivos"},
    "DHER34": {"usTicker": "DHR", "nome": "DANAHER CORPORATION", "setor": "Saúde / Ciências da Vida e Diagnóstico"},
    "INTU34": {"usTicker": "INTU", "nome": "INTUIT INC.", "setor": "Tecnologia / Software Financeiro e Fiscal"},
    "AMAT34": {"usTicker": "AMAT", "nome": "APPLIED MATERIALS INC.", "setor": "Tecnologia / Equipamentos Semicondutores"},
    "LRCX34": {"usTicker": "LRCX", "nome": "LAM RESEARCH CORPORATION", "setor": "Tecnologia / Equipamentos Wafer Fab"},
    "KLAC34": {"usTicker": "KLAC", "nome": "KLA CORPORATION", "setor": "Tecnologia / Controle de Processo Chips"},
    "CATP34": {"usTicker": "CAT", "nome": "CATERPILLAR INC.", "setor": "Indústria / Máquinas Pesadas e Mineração"},
    "DEEC34": {"usTicker": "DE", "nome": "DEERE & COMPANY", "setor": "Indústria / Máquinas Agrícolas"},
    "HONB34": {"usTicker": "HON", "nome": "HONEYWELL INTERNATIONAL", "setor": "Indústria / Automação e Aeroespacial"},
    "GEOO34": {"usTicker": "GE", "nome": "GE AEROSPACE", "setor": "Indústria / Motores Aeronáuticos e Defesa"},
    "LMTB34": {"usTicker": "LMT", "nome": "LOCKHEED MARTIN CORP.", "setor": "Indústria / Defesa e Aeroespacial"},
    "UNPAC34": {"usTicker": "UNP", "nome": "UNION PACIFIC CORPORATION", "setor": "Transporte / Ferrovias de Carga"},
    "BACO34": {"usTicker": "BAC", "nome": "BANK OF AMERICA CORP.", "setor": "Financeiro / Banco Comercial e Invest."},
    "WFCO34": {"usTicker": "WFC", "nome": "WELLS FARGO & COMPANY", "setor": "Financeiro / Banco Varejo e Comercial"},
    "GSGI34": {"usTicker": "GS", "nome": "GOLDMAN SACHS GROUP INC.", "setor": "Financeiro / Investment Banking"},
    "MSBR34": {"usTicker": "MS", "nome": "MORGAN STANLEY", "setor": "Financeiro / Gestão de Patrimônio"},
    "BLK134": {"usTicker": "BLK", "nome": "BLACKROCK INC.", "setor": "Financeiro / Gestão Global de Ativos"},
    "AXPB34": {"usTicker": "AXP", "nome": "AMERICAN EXPRESS COMPANY", "setor": "Financeiro / Cartões e Pagamentos"},
    "SCHW34": {"usTicker": "SCHW", "nome": "CHARLES SCHWAB CORP.", "setor": "Financeiro / Corretora e Custódia"},
    "CTGP34": {"usTicker": "C", "nome": "CITIGROUP INC.", "setor": "Financeiro / Banco Global"},
    "SPGI34": {"usTicker": "SPGI", "nome": "S&P GLOBAL INC.", "setor": "Financeiro / Ratings e Índices"},
    "MCO134": {"usTicker": "MCO", "nome": "MOODY'S CORPORATION", "setor": "Financeiro / Classificação de Risco"},
    "COWC34": {"usTicker": "COST", "nome": "COSTCO WHOLESALE CORP.", "setor": "Varejo / Clube de Compras"},
    "MCDC34": {"usTicker": "MCD", "nome": "MCDONALD'S CORPORATION", "setor": "Consumo / Restaurantes Globais"},
    "SBUB34": {"usTicker": "SBUX", "nome": "STARBUCKS CORPORATION", "setor": "Consumo / Cafeterias Globais"},
    "NIKE34": {"usTicker": "NKE", "nome": "NIKE INC.", "setor": "Consumo / Artigos Esportivos"},
    "LOWC34": {"usTicker": "LOW", "nome": "LOWE'S COMPANIES INC.", "setor": "Varejo / Melhorias Residenciais"},
    "TGTB34": {"usTicker": "TGT", "nome": "TARGET CORPORATION", "setor": "Varejo / Lojas de Departamento"},
    "BKNG34": {"usTicker": "BKNG", "nome": "BOOKING HOLDINGS INC.", "setor": "Consumo / Viagens e Hotelaria Online"},
    "AIRB34": {"usTicker": "ABNB", "nome": "AIRBNB INC.", "setor": "Consumo / Plataforma de Hospedagem"},
    "U1BE34": {"usTicker": "UBER", "nome": "UBER TECHNOLOGIES INC.", "setor": "Tecnologia / Mobilidade e Delivery"},
    "PYPL34": {"usTicker": "PYPL", "nome": "PAYPAL HOLDINGS INC.", "setor": "Financeiro / Pagamentos Digitais"},
    "SHOP34": {"usTicker": "SHOP", "nome": "SHOPIFY INC.", "setor": "Tecnologia / Infraestrutura E-commerce"},
    "SNOW34": {"usTicker": "SNOW", "nome": "SNOWFLAKE INC.", "setor": "Tecnologia / Data Cloud e IA"},
    "PLTR34": {"usTicker": "PLTR", "nome": "PALANTIR TECHNOLOGIES", "setor": "Tecnologia / Software de IA e Defesa"},
    "CRWD34": {"usTicker": "CRWD", "nome": "CROWDSTRIKE HOLDINGS", "setor": "Tecnologia / Cibersegurança"},
    "P2LT34": {"usTicker": "PANW", "nome": "PALO ALTO NETWORKS", "setor": "Tecnologia / Segurança de Redes"},
    "SNPS34": {"usTicker": "SNPS", "nome": "SYNOPSYS INC.", "setor": "Tecnologia / Software EDA para Chips"},
    "CDNS34": {"usTicker": "CDNS", "nome": "CADENCE DESIGN SYSTEMS", "setor": "Tecnologia / Design Eletrônico EDA"},
    "A1MD34": {"usTicker": "AMD", "nome": "ADVANCED MICRO DEVICES", "setor": "Tecnologia / Processadores e GPUs IA"},
    "ITLC34": {"usTicker": "INTC", "nome": "INTEL CORPORATION", "setor": "Tecnologia / Semicondutores e Foundry"},
    "IBMB34": {"usTicker": "IBM", "nome": "INTL. BUSINESS MACHINES", "setor": "Tecnologia / Nuvem Híbrida e IA Corp."},
    "CHVX34": {"usTicker": "CVX", "nome": "CHEVRON CORPORATION", "setor": "Energia / Petróleo, Gás e Químicos"},
    "COPH34": {"usTicker": "COP", "nome": "CONOCOPHILLIPS", "setor": "Energia / Exploração e Produção E&P"},
    "SLBG34": {"usTicker": "SLB", "nome": "SLB (SCHLUMBERGER)", "setor": "Energia / Tecnologia e Serviços O&G"},
    "NEXT34": {"usTicker": "NEE", "nome": "NEXTERA ENERGY INC.", "setor": "Utilidade Pública / Energia Renovável"},
    "DUKB34": {"usTicker": "DUK", "nome": "DUKE ENERGY CORPORATION", "setor": "Utilidade Pública / Energia Elétrica"},
    "SOUB34": {"usTicker": "SO", "nome": "THE SOUTHERN COMPANY", "setor": "Utilidade Pública / Geração e Transm."},
    "VERZ34": {"usTicker": "VZ", "nome": "VERIZON COMMUNICATIONS", "setor": "Telecomunicações / Redes 5G e Fibra"},
    "ATTB34": {"usTicker": "T", "nome": "AT&T INC.", "setor": "Telecomunicações / Conectividade"},
    "TMUS34": {"usTicker": "TMUS", "nome": "T-MOBILE US INC.", "setor": "Telecomunicações / Operadora 5G"},
    "CMCS34": {"usTicker": "CMCSA", "nome": "COMCAST CORPORATION", "setor": "Comunicação / Banda Larga e Mídia"},
    "BOEI34": {"usTicker": "BA", "nome": "THE BOEING COMPANY", "setor": "Indústria / Aviação Comercial e Defesa"},
    "FDXB34": {"usTicker": "FDX", "nome": "FEDEX CORPORATION", "setor": "Transporte / Logística Expressa Global"},
    "UPSS34": {"usTicker": "UPS", "nome": "UNITED PARCEL SERVICE", "setor": "Transporte / Encomendas e Logística"},
    "GMCO34": {"usTicker": "GM", "nome": "GENERAL MOTORS COMPANY", "setor": "Automotivo / Veículos e Mobilidade"},
    "FDMO34": {"usTicker": "F", "nome": "FORD MOTOR COMPANY", "setor": "Automotivo / Veículos e Picapes"},
    "TSLA34": {"usTicker": "TSLA", "nome": "TESLA INC.", "setor": "Automotivo / Veículos Elétricos e IA"},
    "BABA34": {"usTicker": "BABA", "nome": "ALIBABA GROUP HOLDING", "setor": "Consumo & Cloud / E-commerce China"},
    "JDCO34": {"usTicker": "JD", "nome": "JD.COM INC.", "setor": "Varejo / E-commerce e Logística China"},
    "BIDU34": {"usTicker": "BIDU", "nome": "BAIDU INC.", "setor": "Tecnologia / Busca e IA China"},
    "SONY34": {"usTicker": "SONY", "nome": "SONY GROUP CORPORATION", "setor": "Tecnologia / Games, Música e Sensores"},
    "TMCO34": {"usTicker": "TM", "nome": "TOYOTA MOTOR CORPORATION", "setor": "Automotivo / Montadora Global"},
    "VALE3": {"usTicker": "VALE", "nome": "VALE S.A. (REF. B3 / ADR)", "setor": "Mineração / Minério de Ferro e Níquel"},
}

PARITY_MAP = {
    "NVDC34": 48, "GOGL34": 8, "TSMC34": 8, "M1TA34": 20, "BERK34": 35, "JPMC34": 12,
    "ASML34": 50, "MSFT34": 20, "VISA34": 15, "QCOM34": 12, "AVGO34": 8, "MELI34": 120,
    "MSCD34": 20, "EXXO34": 6, "AMZO34": 10, "UNHH34": 35, "MUTC34": 6, "WALM34": 6,
    "AAPL34": 10, "NFLX34": 50, "COCA34": 6, "ORCL34": 10, "JNJB34": 15, "PGCO34": 15,
    "LLYB34": 45, "ADBE34": 35, "ACNB34": 25, "AMGN34": 25, "ABBV34": 15, "CSCO34": 5,
    "CRM334": 25, "TXSA34": 15, "DISB34": 6, "HOME34": 30, "PEP334": 15, "TMOS34": 45,
    "ABTT34": 10, "DHER34": 20, "INTU34": 50, "AMAT34": 15, "LRCX34": 10, "KLAC34": 60,
    "CATP34": 30, "DEEC34": 35, "HONB34": 18, "GEOO34": 15, "LMTB34": 40, "UNPAC34": 20,
    "BACO34": 4, "WFCO34": 6, "GSGI34": 45, "MSBR34": 10, "BLK134": 80, "AXPB34": 25,
    "SCHW34": 6, "CTGP34": 6, "SPGI34": 40, "MCO134": 40, "COWC34": 80, "MCDC34": 25,
    "SBUB34": 8, "NIKE34": 6, "LOWC34": 20, "TGTB34": 12, "BKNG34": 350, "AIRB34": 10,
    "U1BE34": 6, "PYPL34": 6, "SHOP34": 8, "SNOW34": 12, "PLTR34": 4, "CRWD34": 25,
    "P2LT34": 30, "SNPS34": 40, "CDNS34": 25, "A1MD34": 12, "ITLC34": 2, "IBMB34": 18,
    "CHVX34": 12, "COPH34": 8, "SLBG34": 4, "NEXT34": 6, "DUKB34": 10, "SOUB34": 8,
    "VERZ34": 4, "ATTB34": 2, "TMUS34": 18, "CMCS34": 4, "BOEI34": 15, "FDXB34": 25,
    "UPSS34": 12, "GMCO34": 4, "FDMO34": 1, "TSLA34": 32, "BABA34": 8, "JDCO34": 4,
    "BIDU34": 8, "SONY34": 2, "TMCO34": 15, "VALE3": 1,
}

# Aliases alinhados aos tickers presentes no BDR_MAP
B3_ALIASES = {
    "CRM334": ["CRM34.SA"],
    "BLK134": ["BLAK34.SA"],
    "MCO134": ["MCO34.SA"],
    "BACO34": ["BAC34.SA"],
    "UNPAC34": ["UNP34.SA"],
    "SOUB34": ["SO34.SA"],
    "LLYB34": ["LLY34.SA"],
    "PEP334": ["PEPB34.SA"],
    "PLTR34": ["P2LT34.SA"],
    "AIRB34": ["ABNB34.SA"],
    "INTU34": ["I1NT34.SA"],
    "SHOP34": ["S2HO34.SA"],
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
        return prev_map, payload.get("usdBrl")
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


def fetch_bdr_quote_bundle(bdr_ticker):
    primary = f"{bdr_ticker}.SA"
    candidates = [primary] + [a for a in B3_ALIASES.get(bdr_ticker, []) if a != primary]
    for sym in candidates:
        try:
            t_b3 = yf.Ticker(sym)
            hist_1y = t_b3.history(period="1y")
            if not hist_1y.empty:
                last_row = hist_1y.iloc[-1]
                close_val = round(float(last_row["Close"]), 2)
                day_low = round(float(last_row["Low"]), 2) if last_row.get("Low") is not None else close_val
                day_high = round(float(last_row["High"]), 2) if last_row.get("High") is not None else close_val
                min_52w = round(float(hist_1y["Low"].min()), 2)
                max_52w = round(float(hist_1y["High"].max()), 2)
                status = "live" if sym == primary else "alias_live"
                return {
                    "price": close_val,
                    "dayLow": day_low,
                    "dayHigh": day_high,
                    "min52w": min_52w,
                    "max52w": max_52w,
                    "symbol": sym,
                    "status": status,
                }
        except Exception:
            continue
    return None


def main():
    os.makedirs("data", exist_ok=True)
    out_path = os.path.join("data", "bdrs_data.json")
    prev_map, prev_fx = load_previous_data(out_path)

    usd_brl = fetch_usd_brl(prev_fx=prev_fx)
    fx_updated_at = datetime.now(timezone.utc).isoformat()
    print(f"USD/BRL de referência: {usd_brl if usd_brl is not None else 'indisponível'}")

    items = []
    stats = {
        "total": len(BDR_MAP),
        "live_b3": 0,
        "alias_live": 0,
        "fallback_prev": 0,
        "missing_quote": 0,
        "errors": 0,
        "div_sources": {},
    }
    fallback_tickers, missing_tickers, error_tickers = [], [], []

    for idx, (bdr_ticker, meta) in enumerate(BDR_MAP.items(), start=1):
        us_tk = meta["usTicker"]
        prev = prev_map.get(bdr_ticker, {})
        print(f"[{idx}/{len(BDR_MAP)}] Atualizando {bdr_ticker} ({us_tk})...")
        try:
            t_us = yf.Ticker(us_tk)
            info = t_us.info or {}

            qb = fetch_bdr_quote_bundle(bdr_ticker)
            if qb is not None:
                preco_bdr = qb["price"]
                day_low = qb["dayLow"]
                day_high = qb["dayHigh"]
                min_52w = qb["min52w"]
                max_52w = qb["max52w"]
                quote_sym = qb["symbol"]
                quote_status = qb["status"]
                stats["live_b3"] += 1
                if quote_status == "alias_live":
                    stats["alias_live"] += 1
            elif prev.get("preco") is not None:
                preco_bdr = prev["preco"]
                day_low = prev.get("dayLow")
                day_high = prev.get("dayHigh")
                min_52w = prev.get("min52w")
                max_52w = prev.get("max52w")
                quote_sym = prev.get("quoteSymbol")
                quote_status = "fallback_prev"
                stats["fallback_prev"] += 1
                fallback_tickers.append(bdr_ticker)
            else:
                preco_bdr = None
                day_low = None
                day_high = None
                min_52w = None
                max_52w = None
                quote_sym = None
                quote_status = "missing"
                stats["missing_quote"] += 1
                missing_tickers.append(bdr_ticker)

            roe = safe_pct(info.get("returnOnEquity")) if info.get("returnOnEquity") is not None else prev.get("roe")
            marg_liq = safe_pct(info.get("profitMargins")) if info.get("profitMargins") is not None else prev.get("margLiq")
            marg_ebit = safe_pct(info.get("operatingMargins")) if info.get("operatingMargins") is not None else prev.get("margEbit")
            liq_corr = safe_num(info.get("currentRatio")) if info.get("currentRatio") is not None else prev.get("liqCorr")

            # Proteção contra payout em decimal fora de padrão (ex.: > 500%)
            raw_payout = info.get("payoutRatio")
            payout_candidate = safe_pct(raw_payout) if raw_payout is not None else None
            if payout_candidate is not None and 0 <= payout_candidate <= 500:
                payout = payout_candidate
            else:
                payout = prev.get("payout")

            debt_to_equity = info.get("debtToEquity")
            div_bruta_pl = (
                safe_num(float(debt_to_equity) / 100.0)
                if debt_to_equity is not None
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
            lucro_12m_bi = round(float(net_income) / 1e9, 2) if net_income else prev.get("lucro12mBi")

            # Marcação explícita: yfinance não expõe ROIC direto, usa ROA como proxy
            if info.get("returnOnAssets") is not None:
                roic = safe_pct(info.get("returnOnAssets"))
                roic_source = "roa_proxy_yf"
            else:
                roic = prev.get("roic")
                roic_source = prev.get("roicSource", "fallback_prev")

            parity = PARITY_MAP.get(bdr_ticker, prev.get("parity", 1))
            trailing_pe = info.get("trailingPE")
            price_to_book = info.get("priceToBook")
            dy_us = info.get("dividendYield")
            div_rate_us = info.get("dividendRate")

            lpa_ref = round(preco_bdr / trailing_pe, 4) if (preco_bdr and trailing_pe and trailing_pe > 0) else prev.get("lpaRef")
            vpa_ref = round(preco_bdr / price_to_book, 4) if (preco_bdr and price_to_book and price_to_book > 0) else prev.get("vpaRef")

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
                dy_val = float(dy_us) if dy_us is not None else None
                dy_impl_brl = (preco_bdr * dy_val) if (preco_bdr and dy_val is not None and 0 < dy_val < 0.25) else None
                if dy_impl_brl and candidate_brl > dy_impl_brl * 2.5:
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
                "fxUpdatedAt": fx_updated_at,
                "quoteStatus": quote_status,
                "quoteSymbol": quote_sym,
                "divCutoffNote": f"Corte 12m/FX ({div_source})",
                "divSource": div_source,
                "roicSource": roic_source,
                "isEstimated": is_estimated,
                "dataConfidence": data_confidence,
                "preco": preco_bdr,
                "dayLow": day_low,
                "dayHigh": day_high,
                "min52w": min_52w,
                "max52w": max_52w,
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
            stats["div_sources"][div_source] = stats["div_sources"].get(div_source, 0) + 1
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

    if len(items) != len(BDR_MAP):
        raise RuntimeError(
            f"Gravação abortada: esperados {len(BDR_MAP)} BDRs, obtidos {len(items)}."
        )

    updated_at = datetime.now(timezone.utc).isoformat()
    payload = {
        "updatedAt": updated_at,
        "fxUpdatedAt": fx_updated_at,
        "usdBrl": usd_brl,
        "summary": stats,
        "bdrs": items,
    }

    tmp_path = out_path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, out_path)

    print("\n===== RESUMO DA ATUALIZAÇÃO =====")
    print(f"Data/Hora (UTC): {updated_at}")
    print(f"USD/BRL usado:   {usd_brl}")
    print(f"Total no mapa:   {stats['total']}")
    print(f"Cotação live B3: {stats['live_b3']} (via alias: {stats['alias_live']})")
    print(f"Fallback cache:  {stats['fallback_prev']}" + (f" -> {', '.join(fallback_tickers)}" if fallback_tickers else ""))
    print(f"Sem cotação:     {stats['missing_quote']}" + (f" -> {', '.join(missing_tickers)}" if missing_tickers else ""))
    print(f"Erros exceção:   {stats['errors']}" + (f" -> {', '.join(error_tickers)}" if error_tickers else ""))
    print(f"Fontes de D/Y:   {json.dumps(stats['div_sources'], ensure_ascii=False)}")
    print(f"Salvo {out_path} com {len(items)} BDRs.")


if __name__ == "__main__":
    main()
