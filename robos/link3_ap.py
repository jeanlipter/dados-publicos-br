"""AP: Laranjal do Jari (portal Link3 / transparencia.net.br). Le a cronologia de pagamentos por fonte de recurso
(a mesma consulta publica que a pagina faz) e separa a emenda PIX (fonte 1706). So guarda empresas (CNPJ)."""
import re, json, time, requests
import pandas as pd
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)", "Content-Type": "application/json",
     "Origin": "https://www.transparencia.net.br", "Referer": "https://www.transparencia.net.br/portal/609/credores/cronologia"}
B = "https://www.transparencia.net.br"
ORGAOS = {"LARANJAL DO JARI": 609}
def dig(s): return re.sub(r"\D", "", str(s or ""))
def num(v):
    s = str(v or "0").replace("R$", "").strip()
    if "," in s: s = s.replace(".", "").replace(",", ".")
    try: return float(s)
    except ValueError: return 0.0
out, linhas, amostra = ["# Laranjal do Jari — pagamentos por fonte (portal Link3)\n"], [], None
for cid, org in ORGAOS.items():
    for ano in (2023, 2024, 2025, 2026):
        c = requests.post(f"{B}/{org}/credores/combosdata", data=str(ano), headers=H, timeout=60)
        txt = c.text
        try: fr = c.json().get("fonteRecursos", [])
        except Exception: fr = []
        fontes = sorted({f["codigo"] for f in fr if re.search(r"emenda|especial", f.get("nome", ""), re.I) or re.match(r"[12]70[6-9]|[12]5\d\d\.31[12]0", f["codigo"])})
        out.append(f"- {cid} {ano}: HTTP {c.status_code}; fontes de emenda PIX: {fontes or 'nenhuma'}; trecho: {txt[:300]!r}")
        for fonte in fontes:
            for tipo in (0, 1):
                pag = 1
                while pag < 200:
                    body = {"values": {"oc.ano": str(ano), "oc.tipolista": tipo, "oc.status": "", "oc.fonterecurso": fonte,
                                       "orgao": org, "page": pag, "rowsPerPage": 100}}
                    r = requests.post(f"{B}/{org}/credores/list", data=json.dumps(body), headers=H, timeout=90)
                    try: j = r.json()
                    except Exception: break
                    regs = j.get("data") or j.get("rows") or j.get("list") or (j if isinstance(j, list) else [])
                    if isinstance(regs, dict): regs = regs.get("data") or regs.get("rows") or []
                    if not regs: break
                    amostra = amostra or {k: ("CPF-oculto" if re.fullmatch(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}", str(v)) else v) for k, v in regs[0].items()}
                    for x in regs:
                        doc = next((dig(v) for k, v in x.items() if re.search(r"cnpj|cpf|documento", k, re.I) and len(dig(v)) in (11, 14)), "")
                        nome = str(x.get("fornecedor") or "")
                        valor = next((num(v) for k, v in x.items() if re.search(r"valor|pago", k, re.I)), 0.0)
                        sit = next((str(v) for k, v in x.items() if re.search(r"situa|status", k, re.I)), "")
                        linhas.append({"ano": ano, "mun": cid, "fonte": fonte, "cnpj": doc, "empresa": nome, "valor": valor, "situacao": sit})
                    pag += 1; time.sleep(0.5)
out.append(f"\nAmostra de registro: {json.dumps(amostra, ensure_ascii=False)[:900]}")
d = pd.DataFrame(linhas)
if not d.empty:
    d = d[~d.situacao.str.contains("Estorn|Reprov", case=False, na=False)]
    EMP = r"LTDA|EIRELI|\bME\b|\bEPP\b|S/?A\b|ASSOCIA|INSTITUTO|FUNDA|CONSTRU|COMERCI|SERVI|ENGENHARIA|CONSORCIO|COOPERATIVA|EMPREEND|DISTRIBUI|MEDICAMENT|\bLTD"
    pj = d[(d.cnpj.str.len() == 14) | d.empresa.str.upper().str.contains(EMP, regex=True, na=False)]
    p = pj.groupby(["ano", "mun", "cnpj", "empresa"]).valor.sum().reset_index().rename(columns={"valor": "pago"})
    p.to_csv("site_dados/ap_link3_pix_pares.csv.gz", sep=";", index=False, compression="gzip")
    out.append(f"\nPagamentos com emenda PIX: {len(d)} · total R$ {d.valor.sum():,.2f} · a empresas R$ {pj.valor.sum():,.2f}")
    out.append("\n" + p.groupby(["ano"]).pago.sum().reset_index().to_markdown(index=False, floatfmt=",.2f"))
    out.append("\n" + p.groupby(["empresa"]).pago.sum().sort_values(ascending=False).head(10).reset_index().to_markdown(index=False, floatfmt=",.2f"))
open("relatorios/link3_ap.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:7000])
