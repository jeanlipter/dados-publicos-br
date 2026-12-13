import re, json, requests
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36"}
out = ["# TCE-PE API\n"]
for i in [16, 24, 6]:
    h = requests.get(f"https://sistemas.tce.pe.gov.br/DadosAbertos/Exemplo!detalhar?dadosAbertos.id={i}", headers=UA, timeout=60).text
    ent = re.findall(r'id="idEntidade"[^>]*value="([^"]+)"', h)
    params = re.findall(r'name="(?:nomesExemplo|parametros?)[^"]*"[^>]*value="([^"]+)"', h)
    txt = re.sub(r"<script.*?</script>", " ", h, flags=re.S); txt = re.sub(r"<[^>]+>", " ", txt); txt = re.sub(r"\s+", " ", txt)
    out.append(f"\n## id {i}: entidade={ent} params={params}\n{txt[:1800]}")
for url in ["https://sistemas.tce.pe.gov.br/DadosAbertos/DespesasMunicipais!json?ANOREFERENCIA=2025&MES=1",
            "https://sistemas.tce.pe.gov.br/DadosAbertos/Municipios!json"]:
    try:
        r = requests.get(url, headers=UA, timeout=120)
        out.append(f"\n## GET {url}: {r.status_code} {r.headers.get('content-type')} {len(r.text):,}\n```\n{r.text[:1500]}\n```")
    except Exception as e:
        out.append(f"\n## {url}: {e}")
open("relatorios/pe_api_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
