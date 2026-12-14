"""Lê os Diários Oficiais (diariotransparente) de uma cidade e procura leis/decretos de diárias do prefeito."""
import os, re, io, requests, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
CID = os.environ["CIDADE"]            # spmacedonia | spfernandopolispm
IDS = range(int(os.environ["DE"]), int(os.environ["ATE"]))
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
PADRAO = re.compile(r"di[áa]ria", re.I)
FORTE = re.compile(r"(agentes? pol[íi]tic|prefeito e vice|vice-prefeito).{0,400}di[áa]ria|di[áa]ria.{0,400}(agentes? pol[íi]tic|prefeito e vice)|valor da di[áa]ria|UFESP", re.I | re.S)
achados = []
def um(i):
    for data in ["x"]:
        u = f"https://diariotransparente.com.br/publicacoes/download/{CID}/2000-01-01/{i}"
        try:
            r = requests.get(u, headers=UA, timeout=120, allow_redirects=True)
            if r.status_code != 200 or not r.content.startswith(b"%PDF"): return None
            with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
                f.write(r.content); f.flush()
                t = subprocess.run(["pdftotext", "-layout", f.name, "-"], capture_output=True, text=True, timeout=120).stdout
            if FORTE.search(t):
                trechos = []
                for m in FORTE.finditer(t):
                    trechos.append(t[max(0, m.start()-1200): m.end()+2500])
                    if len(trechos) >= 3: break
                data = re.search(r"(\d{1,2} de \w+ de \d{4})", t)
                return (i, data.group(1) if data else "?", trechos)
        except Exception as e:
            return None
with ThreadPoolExecutor(16) as ex:
    for res in ex.map(um, IDS):
        if res: achados.append(res)
out = [f"# Diário Oficial {CID}: edições {IDS.start}–{IDS.stop} com regras de diárias\n", f"Edições com trecho forte: {len(achados)}\n"]
for i, d, tr in achados:
    out.append(f"\n## Edição {i} ({d}) — https://diariotransparente.com.br/publicacoes/download/{CID}/x/{i}\n")
    for t in tr: out.append("```\n" + re.sub(r"\d{3}\.\d{3}\.\d{3}-\d{2}", "[CPF oculto]", t) + "\n```")
open(f"relatorios/diario_{CID}_{IDS.start}.md", "w").write("\n".join(out)[:400000])
