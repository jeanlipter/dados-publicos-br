# Sonda (só estrutura): detalhe de emenda no portal do MA, despesa por favorecido do AP, portais de Nova Brasilândia d'Oeste e Autazes.
import requests, re, urllib3
urllib3.disable_warnings()
s = requests.Session(); s.headers.update({"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"})
out = []
def estr(nome, u, mostrar=False):
    try:
        r = s.get(u, timeout=90, verify=False); t = r.text
        th = [re.sub(r"<[^>]+>|\s+", " ", y).strip() for y in re.findall(r"<th[^>]*>(.*?)</th>", t, re.S)][:30]
        n_c = len(re.findall(r"[0-9]{2}[.][0-9]{3}[.][0-9]{3}/[0-9]{4}-[0-9]{2}", t))
        lk = sorted(set(z.split("?")[0] for z in re.findall(r'(?:href|src|action|url)\s*[=:]\s*["\']([^"\']*(?:api|json|csv|xls|export|favorecido|credor|fornecedor|despesa|empenho|pagamento)[^"\']*)["\']', t, re.I)))[:20]
        out.append("## %s %s → %s %s %d bytes · colunas %s · CNPJs %d\nlinks: %s" % (nome, u, r.url.split("?")[0], r.status_code, len(t), th, n_c, lk))
        if mostrar: out.append("conteúdo (sem dados de pessoas): " + re.sub(r"\s+", " ", t)[:700])
    except Exception as e:
        out.append("## %s erro %s" % (nome, e))
estr("MA detalhe", "https://www.transparencia.ma.gov.br/app/v2/emendasfederais/detalhe/202430430002", True)
estr("AP favorecido", "https://transparencia.ap.gov.br/consulta/2/24/despesa/favorecido")
estr("AP ordem pagamento", "https://transparencia.ap.gov.br/informacoes/ordem_pagamento")
estr("Nova Brasilândia", "https://transparencia.novabrasilandia.ro.gov.br/")
estr("Autazes", "http://servicos.autazes.am.gov.br/portaltransparencia/")
open("relatorios/sondar_lote5.md", "w").write("\n".join(out)); print("\n".join(out))
