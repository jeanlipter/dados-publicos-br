"""ES: emendas ESTADUAIS transferidas às prefeituras (Portal do Estado) x o que a prefeitura pagou com a fonte 701 (convênios do Estado), e para quem."""
import pandas as pd, glob, unicodedata, re
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().replace("-", " ")).strip()
out = ["# ES — emendas estaduais: o que chegou às prefeituras x o que elas pagaram (fonte 701) e para quem\n",
       "Recebido: emendas estaduais do ES com beneficiário prefeitura/município (valor pago pelo Estado).",
       "Pago: TCE-ES, empenhos das prefeituras com fonte 701 (convênios com o Estado), pago no ano + restos a pagar pagos.",
       "Atenção: a fonte 701 também traz convênios estaduais que não vieram de emenda; a comparação é uma aproximação.\n"]
e = pd.read_csv("site_dados/estados/ES_emendas.csv.gz", sep=";", dtype=str)
for c in ["valor_indicado", "empenhado", "liquidado", "pago"]: e[c] = pd.to_numeric(e[c], errors="coerce").fillna(0)
e["ano"] = pd.to_numeric(e.ano, errors="coerce")
out.append(f"Emendas estaduais ES: {len(e):,} · indicado R$ {e.valor_indicado.sum():,.2f} · pago pelo Estado R$ {e.pago.sum():,.2f}")
pm = e[e.beneficiario.map(norm).str.contains(r"MUNICIPIO|PREFEITURA|FUNDO MUNICIPAL")]
out.append(f"Para prefeituras/fundos municipais: {len(pm):,} emendas · pago pelo Estado R$ {pm.pago.sum():,.2f}")
out.append(f"Direto para empresas/entidades: {len(e)-len(pm):,} emendas · pago R$ {e.pago.sum()-pm.pago.sum():,.2f}")
rec = pm[pm.ano >= 2023].assign(mun=pm.municipio.map(norm)).groupby(["ano", "mun"]).pago.sum().rename("recebido").reset_index()
pag = []
for f in sorted(glob.glob("dl/dados-es/empenhos_*.csv.gz")):
    ano = int(re.search(r"(\d{4})", f).group(1)); p = pd.read_csv(f, sep=";", dtype=str)
    p = p[p.CodigoFonteReduzida.astype(str).str.endswith("701")]
    for c in ["Paga", "RPNPPago", "RPPPago"]: p[c] = pd.to_numeric(p.get(c), errors="coerce").fillna(0)
    p["ano"] = ano; p["mun"] = p.EsferaAdministrativa.map(norm); pag.append(p)
pag = pd.concat(pag); pag["pago_total"] = pag.Paga + pag.RPNPPago + pag.RPPPago
porcid = pag.groupby(["ano", "mun"]).pago_total.sum().rename("pago_701").reset_index()
m = rec.merge(porcid, on=["ano", "mun"], how="outer").fillna(0)
m.to_csv("site_dados/es_estadual_recebido_x_pago.csv.gz", index=False, sep=";", compression="gzip")
out.append("\n## Por ano\n\n" + m.groupby("ano")[["recebido", "pago_701"]].sum().to_markdown(floatfmt=",.2f"))
out.append(f"\nCidades sem casar: {sorted(set(rec.mun) - set(porcid.mun))[:20]}")
d = pag[pag.CodigoCredorFornecedor.astype(str).str.replace(r'\D', '', regex=True).str.len() > 11]
emp = d.groupby(["CodigoCredorFornecedor", "NomeCredorFornecedor"]).agg(pago=("pago_total", "sum"), cidades=("mun", "nunique")).sort_values("pago", ascending=False)
emp.reset_index().to_csv("site_dados/es_estadual_empresas.csv.gz", index=False, sep=";", compression="gzip")
out.append("\n## Quem mais recebeu dinheiro de convênio estadual das prefeituras do ES\n\n" + emp.head(15).to_markdown(floatfmt=",.2f"))
ent = e[~e.index.isin(pm.index)].groupby(["beneficiario_cnpj", "beneficiario"]).pago.sum().sort_values(ascending=False)
out.append("\n## Emendas estaduais pagas direto a entidades/empresas (top 15)\n\n" + ent.head(15).to_frame().to_markdown(floatfmt=",.2f"))
open("relatorios/es_ligacao_estadual.md", "w").write("\n".join(out) + "\n"); print("\n".join(out)[:4000])
