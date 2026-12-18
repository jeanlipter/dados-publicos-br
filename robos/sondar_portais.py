"""Lista, nas paginas iniciais de tribunais de contas e portais, os links de dados abertos / despesas
(para achar de onde baixar os pagamentos das prefeituras). So leitura de paginas publicas."""
import re, requests, time
from urllib.parse import urljoin
SITES = {
    "Governo Transparente Macapa": "https://www.governotransparente.com.br/03769490",
    "Macapa despesas": "https://macapa.ap.gov.br/portaldatransparencia/despesas-empenhos-liquidacoes-e-pagamentos/",
    "Macapa emendas": "https://macapa.ap.gov.br/portaldatransparencia/emendas-parlamentares/",
    "Macapa dados abertos": "https://macapa.ap.gov.br/portaldatransparencia/dados-abertos/",
    "TCE-TO portal do cidadao": "https://portaldocidadao.tceto.tc.br/",
    "TCE-MA dashboard cidadao": "https://dashboard-municipal.apps.tcema.tc.br/cidadao",
}
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
CHAVE = re.compile(r"dados|abert|transpar|despes|empenh|pagament|download|api|sicap|sicom|munic", re.I)
out = ["# Links de dados abertos nos portais\n"]
for nome, url in SITES.items():
    try:
        r = requests.get(url, headers=H, timeout=40)
        links = set()
        for href, txt in re.findall(r'<a[^>]+href="([^"#]+)"[^>]*>(.*?)</a>', r.text, re.S | re.I):
            t = re.sub(r"<[^>]+>|\s+", " ", txt).strip()
            if CHAVE.search(href) or CHAVE.search(t):
                links.add(f"- {t[:60]} → {urljoin(url, href)}")
        out.append(f"\n## {nome} ({url}) → HTTP {r.status_code}, {len(links)} links\n" + "\n".join(sorted(links)[:40]))
    except Exception as e:
        out.append(f"\n## {nome}: erro {type(e).__name__}: {str(e)[:150]}")
    time.sleep(2)
open("relatorios/sondar_portais2.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:9000])
