import requests, zipfile, io, collections, re, os
UA={"User-Agent":"Mozilla/5.0 (pesquisa transparencia)"}
out=["# PR — estrutura do arquivo 2025\n"]
f="/tmp/pr2025.zip"
with requests.get("https://pit.tce.pr.gov.br/Arquivos/2025_PIT_TodosArquivos.zip",headers=UA,stream=True,timeout=1800) as r:
    with open(f,"wb") as w:
        for c in r.iter_content(1<<22): w.write(c)
out.append(f"tamanho {os.path.getsize(f):,}")
z=zipfile.ZipFile(f); nomes=z.namelist()
out.append(f"membros {len(nomes)}; primeiros:\n"+"\n".join(nomes[:30]))
temas=collections.Counter(re.sub(r"^.*?_","",re.sub(r"\.zip$","",n.split("/")[-1])) for n in nomes)
out.append("\ntemas: "+str(temas.most_common(40)))
alvo=[n for n in nomes if re.search(r"empenho|despesa|pagamento|liquida",n,re.I)][:3]
for n in alvo:
    zi=zipfile.ZipFile(io.BytesIO(z.read(n)))
    out.append(f"\n## {n}: {zi.namelist()[:20]}")
    for m in zi.namelist()[:6]:
        t=zi.read(m)[:1500].decode("utf-8","replace")
        out.append(f"\n### {m} ({zi.getinfo(m).file_size:,})\n```\n{t}\n```")
open("relatorios/pr_sonda.md","w").write("\n".join(out)+"\n")
