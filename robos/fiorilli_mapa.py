# Mapa: quais prefeituras dos estados sem dados do Tribunal de Contas usam o portal Fiorilli hospedado (contabil.siafic{cidade}.net)
import requests, socket, unicodedata, re, json
from concurrent.futures import ThreadPoolExecutor
UFS = ["AC", "AL", "BA", "GO", "MA", "MT", "PA", "PI", "RO", "RR", "SC", "SE", "TO"]
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
muns = []
for uf in UFS:
    for m in requests.get(f"https://servicodados.ibge.gov.br/api/v1/localidades/estados/{uf}/municipios", timeout=120).json():
        muns.append((uf, m["nome"], m["id"]))
def slug(n): return re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower())
def testa(x):
    uf, nome, cod = x; h = f"contabil.siafic{slug(nome)}.net"
    try: socket.gethostbyname(h)
    except Exception: return None
    base = f"http://{h}/transparencia"
    for emp in ("2", "1"):
        u = (f"{base}/VersaoJson/Despesas/?ConectarExercicio=2025&Listagem=DespesasGerais&DiaInicioPeriodo=01&MesInicialPeriodo=01"
             f"&DiaFinalPeriodo=31&MesFinalPeriodo=01&Ano=2025&Empresa={emp}&MostrarFornecedor=True&MostraDadosConsolidado=True"
             f"&UFParaFiltroCOVID=&MostrarCNPJFornecedor=True&ApenasIDEmpenho=False")
        try:
            r = requests.get(u, headers=H, timeout=180)
            if r.ok and r.text.strip()[:1] == "[":
                j = r.json(); f = j[0] if j else {}
                pix = sum(1 for y in j if str(y.get("FONTE_STN", "")).replace(".", "").startswith("1706"))
                return {"uf": uf, "mun": nome, "ibge": cod, "host": h, "emp": emp, "registros_jan25": len(j), "pix_jan25": pix,
                        "pista_local": str(f.get("NOMEEMPRESA") or f.get("EMPRESANOME") or f.get("UNIDADE") or "")[:80]}
        except Exception:
            pass
    return {"uf": uf, "mun": nome, "ibge": cod, "host": h, "emp": None, "registros_jan25": 0, "pix_jan25": 0, "pista_local": "existe, sem JSON"}
with ThreadPoolExecutor(16) as ex:
    res = [r for r in ex.map(testa, muns) if r]
json.dump(res, open("site_dados/fiorilli_mapa.json", "w"), ensure_ascii=False, indent=1)
out = [f"# Mapa Fiorilli (siafic) — {len(muns)} municípios testados em {len(UFS)} estados\n", f"Endereços que existem: {len(res)} · com dados abertos JSON: {sum(1 for r in res if r['emp'])}\n"]
for uf in UFS:
    rs = [r for r in res if r["uf"] == uf]
    if rs: out.append(f"\n## {uf} ({len(rs)})\n" + "\n".join(f"- {r['mun']}: {r['host']} · entidade {r['emp']} · jan/25 {r['registros_jan25']} registros, {r['pix_jan25']} com emenda PIX" for r in rs))
open("relatorios/fiorilli_mapa.md", "w").write("\n".join(out))
