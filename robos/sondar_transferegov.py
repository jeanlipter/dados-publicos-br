"""Lista os arquivos completos do Transferegov (repositório dadosgov)."""
import re, requests
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
u = "https://api-publica.transferegov.gestao.gov.br/downloads/dadosgov/?restype=container&comp=list"
out = ["# Arquivos do Transferegov\n"]
marker, n = "", 0
while True:
    r = requests.get(u + (f"&marker={marker}" if marker else ""), headers=UA, timeout=120)
    x = r.text
    for nome, tam, data in re.findall(r"<Name>(.*?)</Name>.*?<Last-Modified>(.*?)</Last-Modified>.*?<Content-Length>(\d+)</Content-Length>", x, re.S):
        pass
    blobs = re.findall(r"<Blob>(.*?)</Blob>", x, re.S)
    for b in blobs:
        nome = re.search(r"<Name>(.*?)</Name>", b).group(1)
        tam = re.search(r"<Content-Length>(\d+)</Content-Length>", b)
        dt = re.search(r"<Last-Modified>(.*?)</Last-Modified>", b)
        out.append(f"- {nome} · {int(tam.group(1))/1e6:,.1f} MB · {dt.group(1) if dt else ''}")
        n += 1
    m = re.search(r"<NextMarker>(.*?)</NextMarker>", x)
    if not m or not m.group(1) or n > 3000:
        break
    marker = m.group(1)
if n == 0:
    out.append("status " + str(r.status_code) + "\n```\n" + x[:2000] + "\n```")
open("relatorios/transferegov_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
