"""Emendas estaduais dos estados que publicam em dados abertos: ES, MS e PE (MG tem robô próprio).
Converte tudo para o mesmo formato: uf, ano, deputado, municipio, beneficiario_cnpj, beneficiario, objeto, valor_indicado, empenhado, liquidado, pago, status.
Saída: site_dados/estados/<UF>_emendas.csv.gz e relatorios/estados_abertos.md"""
import io, os, re, json, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
os.makedirs("site_dados/estados", exist_ok=True); os.makedirs("relatorios", exist_ok=True)
out = ["# Emendas estaduais — ES, MS e PE\n"]

def recursos(base, nome):
    return requests.get(base + "/api/3/action/package_show", params={"id": nome}, headers=UA, timeout=60).json()["result"]["resources"]

def ler(url):
    c = requests.get(url, headers=UA, timeout=600).content
    for enc in ("utf-8-sig", "latin-1"):
        for sep in (";", ","):
            try:
                d = pd.read_csv(io.BytesIO(c), sep=sep, dtype=str, encoding=enc)
                if d.shape[1] > 4: return d
            except Exception: pass
    return pd.DataFrame()

def num(s):
    t = s.astype(str).str.replace(r"[R$\s]", "", regex=True)
    t = t.where(~t.str.contains(","), t.str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
    return pd.to_numeric(t, errors="coerce").fillna(0)

def col(d, *p):
    for x in p:
        c = next((c for c in d.columns if re.search(x, c, re.I)), None)
        if c: return c

def padrao(uf, d, ano, m):
    g = lambda k: d[m[k]] if m.get(k) else ""
    f = pd.DataFrame({"uf": uf, "ano": g("ano") if m.get("ano") else ano, "deputado": g("deputado"), "municipio": g("municipio"),
                      "beneficiario_cnpj": g("cnpj"), "beneficiario": g("benef"), "objeto": d[m["objeto"]].astype(str).str[:300] if m.get("objeto") else "",
                      "orgao": g("orgao"), "status": g("status")})
    for k in ["valor_indicado", "empenhado", "liquidado", "pago"]:
        f[k] = num(d[m[k]]) if m.get(k) else 0.0
    return f

def relatar(uf, f, obs=""):
    f.to_csv(f"site_dados/estados/{uf}_emendas.csv.gz", index=False, sep=";", compression="gzip")
    out.append(f"\n## {uf}\n{obs}\nLinhas: {len(f):,} · deputados/autores: {f.deputado.nunique():,} · cidades: {f.municipio.nunique():,} · beneficiários: {f.beneficiario.nunique():,}")
    out.append("\n" + f.groupby("ano")[["valor_indicado", "empenhado", "liquidado", "pago"]].sum().to_markdown(floatfmt=",.2f"))
    out.append("\nAutores com mais valor:\n\n" + f.groupby("deputado")[["valor_indicado", "pago"]].sum().sort_values("valor_indicado", ascending=False).head(10).to_markdown(floatfmt=",.2f"))

# ---------- ES ----------
try:
    rs = recursos("https://dados.es.gov.br", "portal-da-transparencia-emendas-parlamentares-do-estado")
    parts = []
    for r in rs:
        m_ = re.fullmatch(r"Emendas-Estaduais-(20\d\d)\.csv", r["name"].strip())
        if not m_: continue
        d = ler(r["url"])
        parts.append(padrao("ES", d, m_.group(1), {"ano": col(d, r"^AnoEmenda$"), "deputado": col(d, r"^NomeAutor$"), "municipio": col(d, r"^Municipio$"),
                     "cnpj": col(d, r"^CpfCnpjNis$"), "benef": col(d, r"^Favorecido$"), "objeto": col(d, r"^ObjetoFinalidade$"),
                     "orgao": col(d, r"^DescricaoOrgaoExecutor$"), "valor_indicado": col(d, r"^ValorPrevisto$"), "empenhado": col(d, r"^ValorEmpenho$"),
                     "liquidado": col(d, r"^ValorLiquidado$"), "pago": col(d, r"^ValorPago$")}))
    f = pd.concat(parts)
    pf = f.beneficiario_cnpj.astype(str).str.replace(r"\D", "", regex=True).str.len() == 11
    f.loc[pf, "beneficiario_cnpj"] = "CPF oculto"; f.loc[pf, "beneficiario"] = "Pessoa física"
    relatar("ES", f, "Fonte: dados.es.gov.br (Portal da Transparência do ES). Uma linha por emenda x favorecido.")
except Exception as e:
    out.append(f"\n## ES: erro {type(e).__name__}: {e}")

# ---------- MS ----------
try:
    rs = recursos("https://www.dados.ms.gov.br", "emendas-parlamentares")
    parts = []
    for r in rs:
        if not re.search(r"20\d\d", r["name"]) or (r.get("format") or "").upper() not in ("CSV", "XLSX"): continue
        ano = re.search(r"20\d\d", r["name"]).group(0)
        d = ler(r["url"]) if (r.get("format") or "").upper() == "CSV" else pd.read_excel(io.BytesIO(requests.get(r["url"], headers=UA, timeout=300).content), dtype=str)
        if d.empty: continue
        parts.append(padrao("MS", d, ano, {"deputado": col(d, r"^Deputado"), "municipio": col(d, r"^Munic"), "benef": col(d, r"^Benefici"),
                     "objeto": col(d, r"^Objeto"), "orgao": col(d, r"^Órgão|^Orgao"), "status": col(d, r"^Status"), "valor_indicado": col(d, r"^Valor Emenda")}))
    f = pd.concat(parts).drop_duplicates()
    relatar("MS", f, "Fonte: dados.ms.gov.br. O arquivo traz valor da emenda e situação, mas não traz o quanto foi pago (ponto a completar).")
except Exception as e:
    out.append(f"\n## MS: erro {type(e).__name__}: {e}")

# ---------- PE ----------
try:
    rs = recursos("https://dados.pe.gov.br", "emendasparlamentaresestaduais")
    parts = []
    for r in rs:
        if not re.search(r"tabela completa", r["name"], re.I): continue
        c = requests.get(r["url"], headers=UA, timeout=600).content
        d = pd.DataFrame()
        if (r.get("format") or "").upper().strip(".") == "JSON" or r["url"].lower().endswith(".json"):
            js = json.loads(c.decode("utf-8", "replace"))
            if isinstance(js, dict): js = next((v for v in js.values() if isinstance(v, list)), [js])
            d = pd.json_normalize(js).astype(str)
        else:
            for enc in ("utf-8-sig", "latin-1"):
                for sep in (";", ","):
                    try:
                        t = pd.read_csv(io.BytesIO(c), sep=sep, dtype=str, encoding=enc, engine="python", quotechar='"', on_bad_lines="skip")
                        a = col(t, r"^ano$")
                        if a and t[a].astype(str).str.fullmatch(r"20\d\d").mean() > 0.9: d = t; break
                    except Exception: pass
                if not d.empty: break
        out.append(f"- PE arquivo '{r['name']}' ({r.get('format')}): {len(d):,} linhas lidas")
        if d.empty: continue
        if d.empty: continue
        parts.append(padrao("PE", d, None, {"ano": col(d, r"^ano$"), "deputado": col(d, r"^autor$"), "municipio": col(d, r"^municipio$"),
                     "benef": col(d, r"^beneficiario$", r"^nome_credor$"), "objeto": col(d, r"^objeto$"), "orgao": col(d, r"^nome_ug$"),
                     "status": col(d, r"^tipo$"), "valor_indicado": col(d, r"^orcamento_atual$"), "empenhado": col(d, r"^valor_empenhado$"),
                     "liquidado": col(d, r"^valor_liquidado$"), "pago": col(d, r"^valor_pago$")}).assign(modalidade=r["name"]))
    f = pd.concat(parts)
    ruim = ~f.ano.astype(str).str.fullmatch(r"20\d\d")
    out.append(f"\nPE — linhas quebradas no arquivo original (texto com quebra de linha), descartadas e contadas: {ruim.sum():,}")
    f = f[~ruim]
    out.append("\nPE — tabelas usadas: " + "; ".join(sorted(f.modalidade.unique())))
    relatar("PE", f, "Fonte: dados.pe.gov.br (Secretaria da Fazenda de PE). Junta as tabelas completas de cada ano e modalidade (direta, PIX etc.).")
except Exception as e:
    out.append(f"\n## PE: erro {type(e).__name__}: {e}")

open("relatorios/estados_abertos.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:12000])
