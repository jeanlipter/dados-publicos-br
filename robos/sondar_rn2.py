import requests, json
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
B = "https://apidadosabertos.tce.rn.gov.br/api"
out = ["# RN — amostra da API\n"]
r = requests.get(f"{B}/InformacoesBasicasApi/JurisdicionadosTCE/json", headers=UA, timeout=180)
js = r.json(); out.append(f"Jurisdicionados: {len(js)} · campos: {list(js[0].keys())}")
pref = [x for x in js if "PREFEITURA" in json.dumps(x, ensure_ascii=False).upper()]
out.append(f"Prefeituras: {len(pref)} · exemplos: {json.dumps(pref[:3], ensure_ascii=False)[:800]}")
idk = next(k for k in js[0] if "ident" in k.lower() or k.lower() in ("id", "codigo"))
for x in pref[:3]:
    for ano in [2025, 2024]:
        u = f"{B}/EmpenhosLiquidacoesPagamentosApi/Empenhos/json/{ano}/{x[idk]}"
        e = requests.get(u, headers=UA, timeout=300)
        out.append(f"\n## {x.get('nome') or x} {ano} → {e.status_code} {len(e.content):,}\n```\n{e.text[:2000]}\n```")
open("relatorios/rn_amostra.md", "w").write("\n".join(out))
