"""DF: emendas dos deputados distritais. Junta a execução (valores) com o autor (arquivos de emendas à LOA da CLDF) pelo ano + número da emenda."""
import io, os, re, time, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
B = "https://dados.cl.df.gov.br/api/3/action/package_search"
os.makedirs("site_dados/estados", exist_ok=True); os.makedirs("relatorios", exist_ok=True)
out = ["# Distrito Federal — emendas dos deputados distritais\n"]
import traceback
try:
    def num(s):
        t = s.astype(str).str.replace(r"[R$\s]", "", regex=True)
        t = t.where(~t.str.contains(","), t.str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
        return pd.to_numeric(t, errors="coerce").fillna(0)
    ex = pd.read_csv("site_dados/estados/DF_bruto.csv.gz", sep=";", dtype=str) if os.path.exists("site_dados/estados/DF_bruto.csv.gz") else None
    if ex is None:
        p = next(p for p in requests.get(B, params={"q": "Emendas Parlamentares"}, headers=UA, timeout=60).json()["result"]["results"] if p["title"] == "Emendas Parlamentares")
        ex = pd.concat([pd.read_csv(io.BytesIO(requests.get(r["url"], headers=UA, timeout=300).content), sep=None, engine="python", dtype=str) for r in p["resources"] if r["url"].lower().endswith(".csv")])
    for c in ["VL_EMENDA", "VL_EMPENHADO", "VL_LIQUIDADO", "VL_LEI_ALTERACAO"]:
        ex[c] = num(ex[c])
    ex["k"] = ex.ANO_EMENDA.astype(str) + "|" + ex.NR_EMENDA.astype(str).str.split(".").str[0].str.lstrip("0")
    loa = next(p for p in requests.get(B, params={"q": "Orçamentárias"}, headers=UA, timeout=60).json()["result"]["results"] if "Orçament" in p["title"])
    aut = []
    for r in loa["resources"]:
        m = re.search(r"LOA-(\d{4})-PL-\d+-\d+-EMENDAS", r.get("name", ""), re.I)
        if not m or int(m.group(1)) < 2021: continue
        js = None
        for espera in (0, 10, 30, 60):
            time.sleep(espera)
            try:
                js = requests.get(r["url"], headers=UA, timeout=300).json(); break
            except Exception:
                pass
        if js is None:
            out.append(f"- não baixou {r.get('name')}"); continue
        for e in (js if isinstance(js, list) else []):
            ac = e.get("contaFuncionalProgramaticaDeAcrescimo") or {}
            aut.append({"k": f"{m.group(1)}|{str(e.get('numero')).lstrip('0')}", "autor": e.get("autor"), "fase": e.get("fase"), "situacao": e.get("situacao"),
                        "objeto": ac.get("nomeSubtitulo"), "local": ac.get("nomeLocalizacao"),
                        "valor_loa": sum(v.get("valor", 0) or 0 for v in ac.get("valores", []) or [])})
    au = pd.DataFrame(aut).drop_duplicates("k")
    j = ex.merge(au, on="k", how="left")


    lig = j.autor.notna()
    out.append(f"Execução: {len(ex):,} emendas (anos {', '.join(sorted(ex.ANO_EMENDA.dropna().unique()))}) · emendas à LOA com autor: {len(au):,}")
    out.append(f"Ligadas ao autor: {lig.sum():,} de {len(j):,} ({100*lig.mean():.1f}%) · valor ligado R$ {j[lig].VL_EMENDA.sum():,.2f} de R$ {j.VL_EMENDA.sum():,.2f}")
    out.append("\nPor ano (ligadas / total):\n\n" + j.groupby("ANO_EMENDA").agg(emendas=("k", "size"), com_autor=("autor", "count"), valor=("VL_EMENDA", "sum"), empenhado=("VL_EMPENHADO", "sum"), liquidado=("VL_LIQUIDADO", "sum")).to_markdown(floatfmt=",.2f"))
    out.append("\nAutores com mais valor (ligados):\n\n" + j[lig].groupby("autor")[["VL_EMENDA", "VL_LIQUIDADO"]].sum().sort_values("VL_EMENDA", ascending=False).head(15).to_markdown(floatfmt=",.2f"))
    f = pd.DataFrame({"uf": "DF", "ano": j.ANO_EMENDA, "deputado": j.autor, "municipio": "Brasília", "beneficiario_cnpj": "", "beneficiario": j.NOME_UO,
                      "objeto": j.objeto, "orgao": j.NOME_UO, "status": j.STATUS_EMENDA, "valor_indicado": j.VL_EMENDA, "empenhado": j.VL_EMPENHADO,
                      "liquidado": j.VL_LIQUIDADO, "pago": 0.0, "numero": j.NR_EMENDA})
    f.to_csv("site_dados/estados/DF_emendas.csv.gz", index=False, sep=";", compression="gzip")
except Exception:
    out.append("ERRO:\n```\n" + traceback.format_exc()[-2500:] + "\n```")
open("relatorios/estado_DF.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:6000])
