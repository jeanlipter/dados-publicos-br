import requests, re
UA={"User-Agent":"Mozilla/5.0 (pesquisa transparencia)"}
out=["# PR — Download de Dados (PIT)\n"]
for u in ["https://pit.tce.pr.gov.br/Dados/DadosConsulta/Consolidado","https://servicos.tce.pr.gov.br/TCEPR/Tribunal/Relacon/Dados/DadosConsulta/Consolidado","https://pit.tce.pr.gov.br/Dados/DadosConsulta/Consulta"]:
    try:
        r=requests.get(u,headers=UA,timeout=90)
        links=sorted(set(re.findall(r'(?:href|src|url)\s*[=:]\s*["\']([^"\']+)["\']',r.text)))
        out.append(f"\n## {u} → {r.status_code} {len(r.text):,}\n"+"\n".join("- "+l for l in links if any(k in l.lower() for k in ["zip","download","arquivo","dados","ano"]))[:6000])
        out.append("\nTrechos com ano:\n"+"\n".join(set(re.findall(r'[^"\'<>]{0,80}20(?:2[3-6])[^"\'<>]{0,80}',r.text)))[:3000])
    except Exception as e: out.append(f"\n## {u}: ERRO {e}")
open("relatorios/pr_sonda.md","w").write("\n".join(out)+"\n")
