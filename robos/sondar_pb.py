import re, requests
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36"}
js = requests.get("https://dados-abertos.tce.pb.gov.br/assets/index-Cq25HyE6.js", headers=UA, timeout=60).text
out = ["# TCE-PB — ids dos conjuntos\n"]
ids = sorted(set(re.findall(r'id:\s*"([a-z0-9_\-]+)"', js)))
out.append("ids: " + ", ".join(ids[:200]))
for m in re.finditer(r"dados-consolidados", js):
    out.append("…" + js[max(0, m.start()-400):m.start()+200].replace("\n", " ") + "…")
for cand in [i for i in ids if re.search(r"empenh|pagament|despes|liquid", i)][:6]:
    for ano in ["2025", "2026"]:
        u = f"https://download.tce.pb.gov.br/dados-abertos/dados-consolidados/{cand}/{cand}-{ano}.zip"
        try:
            r = requests.head(u, headers=UA, timeout=60, allow_redirects=True)
            out.append(f"- {u}: {r.status_code} {r.headers.get('content-length')}")
        except Exception as e:
            out.append(f"- {u}: {e}")
open("relatorios/pb_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:7000])
