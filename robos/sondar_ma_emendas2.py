# Sonda: página de detalhamento de uma emenda PIX no portal do MA (estrutura, colunas e quantos CNPJs aparecem).
import requests, re, urllib3
urllib3.disable_warnings()
s = requests.Session(); s.headers.update({"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"})
b = "https://www.transparencia.ma.gov.br/app/v2/emendasfederais"
t = s.get(b + "/pesquisar", params={"ano": "2024", "tipo": "Emenda Individual - Transferências Especiais", "autor": "all", "limite": "100"}, timeout=90, verify=False).text
todos = sorted(set(h.split("?")[0] for h in re.findall(r'(?:href|data-url|data-href|onclick)="([^"]*)"', t) if "emenda" in h.lower() or "detalh" in h.lower()))
det = [h for h in re.findall(r'href="([^"]*(?:detalh|emendasfederais/[0-9A-Za-z]+)[^"]*)"', t) if "export" not in h and "pesquisar" not in h]
ex = [d.split("?")[0] for d in det[:3]]
out = ["todos os links de emenda: %s" % todos[:15], "trecho da 1a linha: " + re.sub(r"\s+", " ", re.sub(r"<(?!a )[^>]+>", " ", (re.findall(r"<tbody.*?</tr>", t, re.S) or [""])[0]))[:600]]
out += ["links de detalhe: %d · ex: %s" % (len(det), ex)]
for d in det[:2]:
    u = d if d.startswith("http") else "https://www.transparencia.ma.gov.br" + d
    x = s.get(u.replace("&amp;", "&"), timeout=90, verify=False).text
    th = [re.sub(r"<[^>]+>|\s+", " ", y).strip() for y in re.findall(r"<th[^>]*>(.*?)</th>", x, re.S)]
    n_c = len(re.findall(r"[0-9]{2}[.][0-9]{3}[.][0-9]{3}/[0-9]{4}-[0-9]{2}", x))
    lk = sorted(set(z.split("?")[0] for z in re.findall(r'href="([^"]*(?:empenho|despesa|ob|favorecido|export)[^"]*)"', x)))[:10]
    out.append("detalhe %d bytes · colunas %s · CNPJs %d · links %s" % (len(x), th[:30], n_c, lk))
open("relatorios/sondar_ma_emendas2.md", "w").write("\n".join(out)); print("\n".join(out))
