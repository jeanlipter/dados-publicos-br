# Sonda: portais de transparência dos entes com mais valor ainda sem empresa (só endereços e nomes de links, nunca dados).
import requests, re, urllib3
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
alvos = {"Governo do Maranhão": ["https://www.transparencia.ma.gov.br/", "https://www.transparencia.ma.gov.br/app/despesas"],
         "Cotia SP": ["https://www.cotia.sp.gov.br/", "https://transparencia.cotia.sp.gov.br/"],
         "Jundiá AL": ["https://www.jundia.al.gov.br/", "https://jundia.al.gov.br/transparencia"],
         "Novo Oriente CE": ["https://www.novooriente.ce.gov.br/", "https://transparencia.novooriente.ce.gov.br/"],
         "Nova Brasilândia d'Oeste RO": ["https://novabrasilandia.ro.gov.br/"],
         "Autazes AM": ["https://autazes.am.gov.br/"],
         "Caridade do Piauí PI": ["https://caridadedopiaui.pi.gov.br/"],
         "Luzinópolis TO": ["https://luzinopolis.to.gov.br/"],
         "Governo do Amapá": ["https://transparencia.ap.gov.br/"]}
out = []
for nome, us in alvos.items():
    for u in us:
        try:
            r = requests.get(u, headers=H, timeout=40, verify=False)
            ls = sorted(set(l for l in re.findall(r'href="([^"#]+)"', r.text) if re.search(r"transpar|despes|credor|fornecedor|pagament|empenh|dados.?abertos|api|csv|json", l, re.I)))[:25]
            out.append(f"## {nome} · {u} → {r.url} {r.status_code}\n" + "\n".join(x.split("?")[0][:150] for x in ls))
        except Exception as e:
            out.append(f"## {nome} · {u} erro {type(e).__name__}")
open("relatorios/sondar_maiores.md", "w").write("\n\n".join(out)); print("\n\n".join(out))
