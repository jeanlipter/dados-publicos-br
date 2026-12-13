"""Testa se a plataforma Governo Transparente (usada por Macapá e outras prefeituras) responde a partir do GitHub."""
import requests, re
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = ["# Governo Transparente — acesso pelo GitHub\n"]
for u in ["https://governotransparente.com.br/transparencia/03769490/consulta/consolidada/empenho?clean=false",
          "https://governotransparente.com.br/transparencia/03769490",
          "https://governotransparente.com.br/"]:
    try:
        r = requests.get(u, headers=UA, timeout=60)
        t = r.text
        forms = re.findall(r'<form[^>]*>', t)[:5]
        inputs = sorted(set(re.findall(r'name=["\']([^"\']+)["\']', t)))[:60]
        links = sorted(set(re.findall(r'href=["\']([^"\']*(?:consulta|empenho|export|csv|xls|json|pdf|municip|entidade)[^"\']*)["\']', t, re.I)))[:40]
        out.append(f"\n## {u}\nstatus {r.status_code} · {len(t):,} bytes · título: {(re.search(r'<title>(.*?)</title>', t, re.S) or [None,''])[1].strip()[:150]}\nformulários: {forms}\ncampos: {inputs}\nlinks:\n" + "\n".join('- '+l for l in links))
    except Exception as e:
        out.append(f"\n## {u}\nERRO {type(e).__name__}: {str(e)[:200]}")
open("relatorios/gov_transparente_sonda.md", "w").write("\n".join(out) + "\n")
