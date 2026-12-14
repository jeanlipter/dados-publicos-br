import requests, subprocess, tempfile, re, os
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120"}
u = os.environ.get("URL", "https://diariotransparente.com.br/publicacoes/download/spfernandopolispm/2024-02-05/3075")
r = requests.get(u, headers=UA, timeout=120)
with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
    f.write(r.content); f.flush()
    tx = subprocess.run(["pdftotext", f.name, "-"], capture_output=True, text=True).stdout
i = tx.find("Regulamenta os artigos 60")
open("relatorios/decreto_9609.md", "w").write(re.sub(r"\d{3}\.\d{3}\.\d{3}-\d{2}", "[CPF oculto]", tx[max(0, i-500): i + 15000]))
