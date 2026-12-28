# Sonda: arquivos públicos de "ordem cronológica de pagamentos" do Governo do Amapá (endereços e cabeçalho, sem dados).
import requests, re, urllib3, io
urllib3.disable_warnings()
s = requests.Session(); s.headers.update({"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"})
t = s.get("https://transparencia.ap.gov.br/informacoes/ordem_pagamento", timeout=90, verify=False).text
dl = re.findall(r'href="([^"]+)"[^>]*>\s*(?:<[^>]+>\s*)*(?:Download|Baixar|xls|csv|pdf)', t, re.I)
linhas = re.findall(r"<tr>(.*?)</tr>", t, re.S)
ex = [re.sub(r"<[^>]+>|\s+", " ", l).strip()[:120] for l in linhas[1:6]]
hrefs = sorted(set(h for h in re.findall(r'href="([^"]+)"', t) if re.search(r"\.(xls|xlsx|csv|pdf|ods)|download|arquivo", h, re.I)))
out = ["linhas da tabela: %d · exemplos: %s" % (len(linhas), ex), "links de arquivo (%d): %s" % (len(hrefs), [h[:120] for h in hrefs[:8]])]
if hrefs:
    u = hrefs[0] if hrefs[0].startswith("http") else "https://transparencia.ap.gov.br/" + hrefs[0].lstrip("/")
    r = s.get(u, timeout=120, verify=False)
    out.append("primeiro arquivo: %s %s %s %d bytes · início: %s" % (r.status_code, r.headers.get("content-type"), r.headers.get("content-disposition"), len(r.content), r.content[:120]))
open("relatorios/sondar_ap_ordem.md", "w").write("\n".join(out)); print("\n".join(out))
