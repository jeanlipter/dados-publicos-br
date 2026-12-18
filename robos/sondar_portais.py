"""Lista, nas paginas iniciais de tribunais de contas e portais, os links de dados abertos / despesas
(para achar de onde baixar os pagamentos das prefeituras). So leitura de paginas publicas."""
import re, requests, time
from urllib.parse import urljoin
SITES = {
    "GT export movimentos empenho": "https://www.governotransparente.com.br/transparencia/03769490/dadosabertos/consultarmovimentosdoempenho?datainfo=MTIwMjYxMjE4MTQxN1BQUA==&clean=false",
    "GT export pagamentos": "https://www.governotransparente.com.br/transparencia/03769490/dadosabertos/consultarpagdesporc?datainfo=MTIwMjYxMjE4MTQxN1BQUA==&clean=false",
}
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
CHAVE = re.compile(r"csv|json|xls|xml|export|baix|dados|abert|transpar|despes|empenh|pagament|download|api|sicap|sicom|munic", re.I)
out = ["# Links de dados abertos nos portais\n"]
for nome, url in SITES.items():
    try:
        r = requests.get(url, headers=H, timeout=40)
        links = set()
        out.append("Formularios: " + str(re.findall(r"<form[^>]*>", r.text)[:5]) + " Inputs: " + str(re.findall(r"<(?:input|select)[^>]*name=\"([^\"]+)\"", r.text)[:30]))
        for href, txt in re.findall(r'<a[^>]+href="([^"#]+)"[^>]*>(.*?)</a>', r.text, re.S | re.I):
            t = re.sub(r"<[^>]+>|\s+", " ", txt).strip()
            if CHAVE.search(href) or CHAVE.search(t):
                links.add(f"- {t[:60]} → {urljoin(url, href)}")
        out.append(f"\n## {nome} ({url}) → HTTP {r.status_code}, {len(links)} links\n" + "\n".join(sorted(links)[:60]) + "\n\nTrecho: " + re.sub(r"<[^>]+>|\s+", " ", r.text)[:3500])
    except Exception as e:
        out.append(f"\n## {nome}: erro {type(e).__name__}: {str(e)[:150]}")
    time.sleep(2)
open("relatorios/sondar_portais4.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:9000])
