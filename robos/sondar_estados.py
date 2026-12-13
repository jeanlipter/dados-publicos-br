"""Parte 1.10: procura emendas de deputados estaduais nos portais de dados abertos dos 27 estados.
Tenta o catálogo padrão (CKAN) de cada estado e busca por "emenda". Resultado: relatorios/estados_sonda.md"""
import requests, json
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
UFS = {"AC": "acre", "AL": "al", "AP": "ap", "AM": "am", "BA": "ba", "CE": "ce", "DF": "df", "ES": "es", "GO": "go", "MA": "ma", "MT": "mt",
       "MS": "ms", "MG": "mg", "PA": "pa", "PB": "pb", "PR": "pr", "PE": "pe", "PI": "pi", "RJ": "rj", "RN": "rn", "RS": "rs", "RO": "ro",
       "RR": "rr", "SC": "sc", "SP": "sp", "SE": "se", "TO": "to"}
out = ["# Emendas estaduais — o que cada estado publica em dados abertos\n"]
achou = {}
for uf, s in UFS.items():
    bases = [f"https://dados.{s}.gov.br", f"https://www.dados.{s}.gov.br", f"https://dadosabertos.{s}.gov.br", f"https://dadosabertos.{s}.gov.br/ckan"]
    if uf == "AC": bases.insert(0, "https://dados.ac.gov.br")
    linha = f"- **{uf}**: "
    for b in bases:
        try:
            r = requests.get(b + "/api/3/action/package_search", params={"q": "emenda", "rows": 20}, headers=UA, timeout=25)
            js = r.json()
            res = js["result"]["results"]
            pk = [p for p in res if "emenda" in (p.get("title", "") + p.get("name", "")).lower()]
            linha += f"catálogo {b} ✓ — {len(pk)} conjunto(s) de emendas"
            for p in pk[:5]:
                fmts = sorted({(x.get('format') or '?').upper() for x in p.get("resources", [])})
                linha += f"\n    - {p.get('title')} · {len(p.get('resources', []))} arquivos ({', '.join(fmts)}) · {b}/dataset/{p.get('name')}"
            achou[uf] = len(pk)
            break
        except Exception:
            continue
    else:
        linha += "sem catálogo de dados abertos padrão encontrado"
    out.append(linha)
out.append(f"\nEstados com conjunto de emendas no catálogo: {sum(1 for v in achou.values() if v)} · com catálogo mas sem emendas: {sum(1 for v in achou.values() if not v)} · sem catálogo: {27 - len(achou)}")
open("relatorios/estados_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
