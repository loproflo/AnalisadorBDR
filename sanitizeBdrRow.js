/**
 * Guardas de saneamento e calculo seguro de D/Y para o front-end do AnalisadorBDR.
 * Trata outliers observados na auditoria de 2026-12-21 (ex.: BERK34, TSMC34, TMCO34, VALE3, VERZ34).
 */

export function sanitizeBdrRow(row) {
  const preco =
    typeof row.preco === "number" && Number.isFinite(row.preco) && row.preco > 0
      ? row.preco
      : null;

  const div12m =
    typeof row.div12mRef === "number" && Number.isFinite(row.div12mRef) && row.div12mRef >= 0
      ? row.div12mRef
      : null;

  const dyCalc =
    preco !== null && div12m !== null
      ? Number(((div12m / preco) * 100).toFixed(2))
      : null;

  const payoutFlag =
    typeof row.payout === "number" && (row.payout < 0 || row.payout > 250);
  const vpaFlag =
    typeof row.vpaRef === "number" && row.vpaRef > 10000; // ex.: BERK34
  const divLiqPlFlag =
    typeof row.divLiqPl === "number" && Math.abs(row.divLiqPl) > 500;
  const highDyCheckFlag =
    dyCalc !== null && dyCalc > 7.0; // ex.: VERZ34 para conferencia manual de paridade/proventos

  return {
    ...row,
    dyCalc,
    dyDisplay: dyCalc !== null ? `${dyCalc.toFixed(2)}%` : "—",
    quoteBadge: row.quoteStatus || (preco !== null ? "live" : "missing"),
    flags: {
      payoutFlag,
      vpaFlag,
      divLiqPlFlag,
      highDyCheckFlag,
    },
  };
}
