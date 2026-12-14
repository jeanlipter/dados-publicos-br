import requests, re, html
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
out = []
for u in ["https://leis.org/municipais/sp/fernandopolis/lei/decreto/2024/9609/decreto-n-9609-2024-regulamenta-os-artigos-60-66-e-seguintes-do-estatuto-dos-servidores-publicos-municipais-lei-complementar-n-01-92-e-a-lei-municipal-n-5405-de-13-de-julho-de-2023",
          "https://leismunicipais.com.br/a/sp/f/fernandopolis/decreto/2024/961/9609/decreto-n-9609-2024"]:
    try:
        r = requests.get(u, headers=UA, timeout=90)
        t = html.unescape(re.sub(r"<[^>]+>", "\n", r.text)); t = re.sub(r"\n\s*\n+", "\n", t)
        i = t.find("Art. 1")
        out.append(f"## {u} → {r.status_code}\n" + t[max(0, i-300): i + 9000])
    except Exception as e: out.append(f"## {u} ERRO {e}")
open("relatorios/decreto_fer_diarias.md", "w").write("\n".join(out))
