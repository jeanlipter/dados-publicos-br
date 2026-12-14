"""Usa a busca do diariotransparente (palavra-chave) e o site da Câmara de Macedônia para achar a lei de diárias do prefeito."""
import re, requests, subprocess, tempfile, html, json
from urllib.parse import urljoin
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
S = requests.Session(); S.headers.update(UA)
out = ["# Busca da lei de diárias — Macedônia e Fernandópolis\n"]
def salva(): open("relatorios/diarias_lei_busca.md", "w").write("\n".join(out)[:500000])
r = S.get("https://diariotransparente.com.br/publicacoes", timeout=60); t = r.text
forms = re.findall(r"<form[^>]*>.*?</form>", t, re.S)
out.append("## Formulário de busca\n```\n" + "\n".join(f[:3000] for f in forms)[:6000] + "\n```")
sel = re.findall(r'<option[^>]*value="([^"]*)"[^>]*>\s*([^<]*(?:Maced|Fernand)[^<]*)<', t)
out.append(f"Opções achadas: {sel}"); salva()
fm = next((f for f in forms if "palavra" in f.lower() or "busca" in f.lower() or "keyword" in f.lower()), forms[0] if forms else "")
acao = re.search(r'action="([^"]*)"', fm); acao = urljoin(r.url, html.unescape(acao.group(1))) if acao else r.url
metodo = (re.search(r'method="([^"]*)"', fm) or [None, "get"])[1].lower()
nomes = re.findall(r'name="([^"]+)"', fm)
out.append(f"ação={acao} método={metodo} campos={nomes}"); salva()
csrf = {n: v for n, v in re.findall(r'<input[^>]*name="([^"]+)"[^>]*value="([^"]*)"', fm) if "token" in n.lower()}
cmun = next((n for n in nomes if re.search(r"munic|cliente|orgao|cidade", n, re.I)), None)
cpal = next((n for n in nomes if re.search(r"palav|busca|termo|q$|keyword|texto", n, re.I)), None)
links = {}
for val, rot in sel:
    for termo in ["diárias", "diária prefeito", "concessão de diárias", "diárias agentes políticos"]:
        dados = dict(csrf); dados[cmun] = val; dados[cpal] = termo
        rr = S.post(acao, data=dados, timeout=90) if metodo == "post" else S.get(acao, params=dados, timeout=90)
        ls = sorted(set(re.findall(r'href="([^"]*/publicacoes/(?:download|visualizar)/[^"]+)"', rr.text)))
        out.append(f"\n### {rot.strip()} · “{termo}” → HTTP {rr.status_code}, {len(ls)} edições")
        for l in ls: links[urljoin(rr.url, html.unescape(l)).replace("/visualizar/", "/download/")] = rot.strip()
salva()
FORTE = re.compile(r"(agentes? pol[íi]tic|prefeito|vice-prefeito).{0,300}di[áa]ria|di[áa]ria.{0,300}(agentes? pol[íi]tic|prefeito)", re.I | re.S)
LEI = re.compile(r"(LEI|DECRETO)[^\n]{0,40}N[º°o]\.?\s*[\d\.]+[^\n]{0,120}", re.I)
out.append(f"\n## Lendo {len(links)} edições")
for u, rot in list(links.items())[:400]:
    try:
        rr = S.get(u, timeout=120)
        if not rr.content.startswith(b"%PDF"): continue
        with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
            f.write(rr.content); f.flush()
            tx = subprocess.run(["pdftotext", "-layout", f.name, "-"], capture_output=True, text=True, timeout=120).stdout
        for m in FORTE.finditer(tx):
            ini = max(0, m.start() - 2500); tre = tx[ini: m.end() + 3500]
            if re.search(r"R\$|UFESP|valor", tre, re.I):
                out.append(f"\n### {rot} — {u}\n```\n" + re.sub(r"\d{3}\.\d{3}\.\d{3}-\d{2}", "[CPF oculto]", tre) + "\n```")
                break
        salva()
    except Exception as e:
        out.append(f"erro {u} {e}")
# Câmara de Macedônia: páginas de legislação
for u in ["https://www.camaramacedonia.sp.gov.br/legislacao", "https://www.camaramacedonia.sp.gov.br/leis", "https://www.camaramacedonia.sp.gov.br/"]:
    try:
        rr = S.get(u, timeout=60)
        ls = sorted(set(re.findall(r'href="([^"]+)"', rr.text)))
        out.append(f"\n## {u} → {rr.status_code}\n" + "\n".join("- " + l for l in ls if re.search(r"lei|legisl|norma|busca|pesquis", l, re.I))[:3000])
    except Exception as e: out.append(f"{u} erro {e}")
salva()
