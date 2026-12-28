# Sonda: estrutura da página de detalhe de uma emenda PIX no portal do MA (colunas, nº de CNPJs; sem guardar dados).
import requests, re, urllib3
urllib3.disable_warnings()
s = requests.Session(); s.headers.update({"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"})
out = []
for cod in ["202430430002", "202416510001"]:
    x = s.get("https://www.transparencia.ma.gov.br/app/v2/emendasfederais/detalhe/" + cod, timeout=90, verify=False).text
    th = [re.sub(r"<[^>]+>|\s+", " ", y).strip() for y in re.findall(r"<th[^>]*>(.*?)</th>", x, re.S)]
    n_c = len(re.findall(r"[0-9]{2}[.][0-9]{3}[.][0-9]{3}/[0-9]{4}-[0-9]{2}", x))
    h2 = [re.sub(r"<[^>]+>|\s+", " ", y).strip() for y in re.findall(r"<h[2-5][^>]*>(.*?)</h[2-5]>", x, re.S)][:15]
    lk = sorted(set(z.split("?")[0] for z in re.findall(r'href="([^"]*(?:export|empenho|ob|despesa|favorecido)[^"]*)"', x)))[:10]
    out.append("%s: %d bytes · títulos %s · colunas %s · CNPJs %d · links %s" % (cod, len(x), h2, th[:40], n_c, lk))
open("relatorios/sondar_ma_emendas3.md", "w").write("\n".join(out)); print("\n".join(out))
