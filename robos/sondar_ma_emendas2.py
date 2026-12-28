# Sonda: página de detalhamento de uma emenda PIX no portal do MA (estrutura, colunas e quantos CNPJs aparecem).
import requests, re, urllib3
urllib3.disable_warnings()
s = requests.Session(); s.headers.update({"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"})
b = "https://www.transparencia.ma.gov.br/app/v2/emendasfederais"
t = s.get(b + "/pesquisar", params={"ano": "2024", "tipo": "Emenda Individual - Transferências Especiais", "autor": "all", "limite": "100"}, timeout=90, verify=False).text
det = sorted(set(re.findall(r'href="([^"]*emendasfederais/[^"]*(?:detalh|show|view|\d{6,})[^"]*)"', t)))
out = [f"links de detalhe: {len(det)} · ex: {[d.split('?')[0] for d in det[:3]]}"]
for d in det[:2]:
    u = d if d.startswith("http") else "https://www.transparencia.ma.gov.br" + d
    x = s.get(u.replace("&amp;", "&"), timeout=90, verify=False).text
    th = [re.sub(r"<[^>]+>|\s+", " ", y).strip() for y in re.findall(r"<th[^>]*>(.*?)</th>", x, re.S)]
    out.append(f"detalhe {len(x)} bytes · colunas {th[:30]} · CNPJs {len(re.findall(r'[0-9]{2}[.][0-9]{3}[.][0-9]{3}/[0-9]{4}-[0-9]{2}', x))} · links {sorted(set(z.split('?')[0] for z in re.findall(r'href=\"([^\"]*(?:empenho|despesa|ob|favorecido|export)[^\"]*)\"', x)))[:10]}")
open("relatorios/sondar_ma_emendas2.md", "w").write("\n".join(out)); print("\n".join(out))
