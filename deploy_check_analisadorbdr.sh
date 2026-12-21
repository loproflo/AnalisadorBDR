#!/usr/bin/env bash
set -euo pipefail

LOCAL_JSON="${1:-data/bdrs_data.json}"
LIVE_URL="https://analisadorbdr.pages.dev/data/bdrs_data.json"

echo "==> 1. Validando arquivo local: ${LOCAL_JSON}"
python3 - "$LOCAL_JSON" <<'PY'
import json, sys
path = sys.argv[1]
with open(path, encoding="utf-8") as f:
    d = json.load(f)
bdrs = d.get("bdrs", [])
summary = d.get("summary", {})
missing = [r.get("ticker") for r in bdrs if r.get("quoteStatus") == "missing" or not r.get("preco")]
print(f"updatedAt={d.get('updatedAt')} usdBrl={d.get('usdBrl')} len(bdrs)={len(bdrs)} errors={summary.get('errors')}")
print(f"missing_count={len(missing)} -> {missing}")
assert len(bdrs) == 100, f"Esperado 100 BDRs, obtido {len(bdrs)}"
assert summary.get("errors", 0) == 0, "Erros detectados no summary"
PY

echo "==> 2. Verificando deploy em produção: ${LIVE_URL}"
curl -fsSL "${LIVE_URL}" -o /tmp/live_bdrs_data.json
python3 - /tmp/live_bdrs_data.json <<'PY'
import json, sys
with open(sys.argv[1], encoding="utf-8") as f:
    d = json.load(f)
bdrs = d.get("bdrs", [])
print(f"LIVE updatedAt={d.get('updatedAt')} usdBrl={d.get('usdBrl')} len(bdrs)={len(bdrs)}")
tickers = {r.get("ticker"): r for r in bdrs}
for t in ["NVDC34", "VERZ34", "EXXO34", "COCA34", "BERK34"]:
    r = tickers.get(t)
    print(f"  {t}: status={r and r.get('quoteStatus')} preco={r and r.get('preco')} div12mRef={r and r.get('div12mRef')}")
PY
