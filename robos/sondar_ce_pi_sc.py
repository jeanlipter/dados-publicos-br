import requests, re, json
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = ["# CE, PI, SC — sondagem\n"]
def g(u, **kw):
    return requests.get(u, headers=UA, timeout=90, **kw)
try:
    t = g("https://api-dados-abertos.tce.ce.gov.br/sim/swagger-initializer.js").text
    out.append("## CE swagger-initializer\n```\n" + t[:800] + "\n```")
    for u in re.findall(r'url:\s*["\']([^"\']+)["\']', t):
        full = u if u.startswith("http") else "https://api-dados-abertos.tce.ce.gov.br/sim/" + u.lstrip("./")
        r = g(full); out.append(f"spec {full} → {r.status_code} {len(r.content):,}")
        try:
            spec = r.json()
        except Exception:
            import yaml; spec = yaml.safe_load(r.text)
        for p, ms in (spec.get("paths") or {}).items():
            for m, d in ms.items():
                out.append(f"- {m.upper()} {p} · {[x.get('name') for x in d.get('parameters', []) if isinstance(x, dict)]}")
except Exception as e: out.append(f"CE ERRO {e}")
for nome, u in [("PI", "https://www.tcepi.tc.br/portaldacidadania/dados-abertos"), ("SC", "https://www.tcesc.tc.br/"), ("SC2", "https://servicos.tcesc.tc.br/"), ("TO", "https://www.tceto.tc.br/"), ("MA", "https://www.tcema.tc.br/")]:
    try:
        r = g(u); t = r.text
        links = sorted(set(re.findall(r'href=["\']([^"\']+)["\']', t)))
        out.append(f"\n## {nome} {u} → {r.status_code}\n" + "\n".join("- " + l for l in links if re.search(r"dado|abert|api|csv|zip|json|despes|empenh|download|sicom|sim", l, re.I))[:3000])
    except Exception as e: out.append(f"\n## {nome} ERRO {e}")
open("relatorios/ce_pi_sc.md", "w").write("\n".join(out) + "\n")
