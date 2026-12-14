"""RJ: gastos (empenhos) e contratos das 91 prefeituras fluminenses pela API do TCE-RJ."""
import os, re, json, time, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
B = "https://dados.tcerj.tc.br/api/v1/"
ANOS = (os.environ.get("ANOS") or "2026 2025 2024 2023").split()
os.makedirs("site_dados/rj", exist_ok=True); os.makedirs("relatorios", exist_ok=True)
out = ["# RJ — gastos e contratos das prefeituras (API do TCE-RJ)\n", "Fonte: https://dados.tcerj.tc.br/api/v1/docs\n"]
def pega(rota, ano):
    for espera in (0, 20, 60, 180):
        time.sleep(espera)
        try:
            r = requests.get(B + rota, params={"ano": ano, "jsonfull": "true"}, headers=UA, timeout=1800)
            r.raise_for_status()
            js = json.loads(r.content.decode("utf-8-sig"))
            if isinstance(js, dict): js = next(v for v in js.values() if isinstance(v, list))
            return pd.DataFrame(js)
        except Exception as e:
            erro = e
    raise RuntimeError(f"{rota} {ano}: {erro}")
def oculta(d, col_doc, col_tipo=None, col_nome=None):
    doc = d[col_doc].astype(str)
    pf = doc.str.contains(r"\*") | (doc.str.replace(r"\D", "", regex=True).str.len() == 11)
    if col_tipo: pf |= d[col_tipo].astype(str).str.upper().str.startswith("F")
    d.loc[pf, col_doc] = "CPF oculto"
    if col_nome: d.loc[pf, col_nome] = "Pessoa física"
    return d
for ano in ANOS:
    out.append(f"\n## {ano}")
    try:
        d = pega("empenho_municipio", ano)
        for c in ["Empenhado", "Liquidado", "Pago"]: d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0)
        tot = d[["Empenhado", "Liquidado", "Pago"]].sum()
        d = oculta(d, "CPFCNPJ", "TipoPessoa")
        fonte = [c for c in d.columns if re.search(r"fonte|recurso", c, re.I)][:2]
        out.append(f"Colunas de fonte do recurso: {fonte} · todas: {list(d.columns)}")
        kk = ["Ente", "Unidade", "CPFCNPJ", "Funcao"] + fonte
        d[kk] = d[kk].fillna("(não informado)").astype(str)
        g = d.groupby(kk)[["Empenhado", "Liquidado", "Pago"]].sum().reset_index()
        g.to_csv(f"site_dados/rj/pagamentos_{ano}.csv.gz", index=False, sep=";", compression="gzip")
        out.append(f"Gastos: {len(d):,} linhas · cidades {d.Ente.nunique()} · credores {g.CPFCNPJ.nunique():,} · empenhado R$ {tot.Empenhado:,.2f} · liquidado R$ {tot.Liquidado:,.2f} · pago R$ {tot.Pago:,.2f}")
        out.append(f"Conferência resumo = total (pago): diferença R$ {abs(g.Pago.sum() - tot.Pago):,.2f}")
        out.append("\nPago por cidade (10 maiores):\n\n" + g.groupby("Ente").Pago.sum().sort_values(ascending=False).head(10).to_frame().to_markdown(floatfmt=",.2f"))
    except Exception as e:
        out.append(f"Gastos: FALHA {e}")
    try:
        c = pega("contratos_municipio", ano)
        c = oculta(c, "CNPJCPFContratado", "TipoPessoa", "Contratado")
        for k in ["ValorContrato", "ValorEmpenhado", "ValorLiquidado", "ValorPago"]: c[k] = pd.to_numeric(c[k], errors="coerce")
        c.to_csv(f"site_dados/rj/contratos_{ano}.csv.gz", index=False, sep=";", compression="gzip")
        out.append(f"\nContratos: {len(c):,} · cidades {c.Ente.nunique()} · valor R$ {c.ValorContrato.sum():,.2f} · com recurso da União marcado: {(c.PossuiRecursoDaUniao.astype(str).str.contains('Uni', case=False)).sum():,}")
    except Exception as e:
        out.append(f"\nContratos: FALHA {e}")
open("relatorios/rj_prefeituras.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
