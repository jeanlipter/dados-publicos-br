"""AP: contratos das prefeituras Fiorilli (dados abertos JSON, uso livre) e ligacao com o que foi pago com emenda PIX.
So guarda contratos com empresa (CNPJ); contrato com pessoa fisica fica fora."""
import re, time, requests
import pandas as pd
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
CIDADES = {"SANTANA": "santana", "CUTIAS": "cutias", "MAZAGAO": "mazagao", "PRACUUBA": "pracuuba", "AMAPA": "amapa", "SERRA DO NAVIO": "serradonavio"}
def dig(s): return re.sub(r"\D", "", str(s or ""))
def num(s):
    s = str(s or "0").strip()
    if "," in s: s = s.replace(".", "").replace(",", ".")
    try: return float(s)
    except ValueError: return 0.0
def pega(u):
    for t in (0, 10, 30):
        time.sleep(t)
        try:
            r = requests.get(u, headers=H, timeout=600)
            if r.ok and r.text.strip()[:1] == "[": return r.json()
        except Exception: pass
    return None
out, linhas, chaves = ["# Amapá — contratos das prefeituras (Fiorilli) × emenda PIX\n"], [], set()
for cid, slug in CIDADES.items():
    b = f"http://contabil.siafic{slug}.net/transparencia"
    n = 0
    for ano in (2023, 2024, 2025, 2026):
        j = []
        for emp, cons in (("2", "True"), ("1", "True"), ("2", "False"), ("1", "False")):
            j = pega(f"{b}/VersaoJson/LicitacoesEContratos/?ConectarExercicio={ano}&Listagem=Contratos&Ano={ano}&Empresa={emp}&MostraDadosConsolidado={cons}&ContratosApenasPublicados=False") or []
            if j: break
        for x in j:
            chaves.update(x.keys())
            doc = dig(x.get("INSMF"))
            if len(doc) not in (11, 14):
                doc = next((dig(v) for k, v in x.items() if re.search(r"CNPJ|CGC", k, re.I) and len(dig(v)) == 14), "")
            valor = next((num(v) for k, v in x.items() if re.search(r"VALOR|VLR", k, re.I) and num(v) > 0), 0.0)
            objeto = str(x.get("OBJETO_COMPLETO") or x.get("OBJETO") or "")
            nome = str(x.get("FORNECEDOR") or "")
            numero = str(x.get("CONTRATONUM") or x.get("CODIGO") or "")
            if len(doc) == 14:
                linhas.append({"mun": cid, "ano": ano, "cnpj": doc, "empresa": nome, "numero": numero, "objeto": objeto[:300], "valor": valor}); n += 1
    out.append(f"- {cid}: {n} contratos com empresa (2023–2026)" if n else f"- {cid}: portal não devolveu contratos")
    print(out[-1], flush=True)
out.append("\nCampos vistos: " + ", ".join(sorted(chaves)))
vk = sorted(k for k in chaves if "VAL" in k.upper()); out.append("Campos de valor: " + ", ".join(vk))
c = pd.DataFrame(linhas)
if not c.empty:
    c.to_csv("site_dados/ap_contratos_fiorilli.csv.gz", sep=";", index=False, compression="gzip")
    p = pd.read_csv("site_dados/ap_pix_pares.csv.gz", sep=";", dtype={"cnpj": str})
    pp = p.groupby(["mun", "cnpj", "empresa"]).pago.sum().reset_index()
    cc = c.groupby(["mun", "cnpj"]).agg(contratos=("numero", "nunique"), valor=("valor", "sum"), objeto=("objeto", "first")).reset_index()
    m = pp.merge(cc, on=["mun", "cnpj"], how="left")
    fi = m[m.mun.isin(c.mun.unique())]
    lig = fi[fi.contratos.notna()]
    out.append(f"\n## Ligação (cidades com contratos lidos)\n\nPago com emenda PIX: R$ {fi.pago.sum():,.2f} · com contrato da própria prefeitura: R$ {lig.pago.sum():,.2f} ({(lig.pago.sum()/max(fi.pago.sum(),1))*100:.0f}%)")
    out.append("\n" + fi.sort_values("pago", ascending=False).head(15)[["mun", "empresa", "pago", "contratos", "valor", "objeto"]].fillna("—").to_markdown(index=False, floatfmt=",.2f"))
open("relatorios/fiorilli_contratos_ap.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[-6000:])
