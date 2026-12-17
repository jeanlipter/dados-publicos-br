"""MG: baixa da pasta do Drive (compartilhada pelo Jean) o pacote SICOM de Empenhos do TCE-MG
e descreve a estrutura (colunas, exemplos sem CPF) para montar o robo definitivo."""
import os, glob, io, zipfile, subprocess, sys
import pandas as pd
PASTA = "https://drive.google.com/drive/folders/1MPr-GzhEA0iERXq0TEgTq53DrG_6ZP10"
D = os.path.expanduser("~/mg_sicom"); os.makedirs(D, exist_ok=True)
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--user", "--break-system-packages", "gdown"], check=False)
subprocess.run([sys.executable, "-m", "gdown", "--folder", PASTA, "-O", D, "--remaining-ok"], check=False)
out = ["# MG — pacote SICOM (TCE-MG) recebido pelo Drive\n"]
for f in sorted(glob.glob(f"{D}/**/*", recursive=True)):
    if os.path.isfile(f): out.append(f"- {os.path.relpath(f, D)} — {os.path.getsize(f)/1e6:.1f} MB")
for z in sorted(glob.glob(f"{D}/**/*.zip", recursive=True))[:3]:
    try:
        Z = zipfile.ZipFile(z); nomes = Z.namelist()
        out.append(f"\n## {os.path.basename(z)}: {len(nomes)} itens; ex.: {nomes[:3]}")
        interno = nomes[0]
        dado = Z.read(interno)
        if interno.endswith(".zip"):
            Z2 = zipfile.ZipFile(io.BytesIO(dado))
            out.append(f"Dentro de {interno}: {Z2.namelist()}")
            for n in Z2.namelist():
                d = pd.read_csv(io.BytesIO(Z2.read(n)), sep=";", dtype=str, encoding="latin-1", nrows=3, on_bad_lines="skip")
                out.append(f"\n### {n}\nColunas: {list(d.columns)}")
    except Exception as e:
        out.append(f"erro em {z}: {e}")
open("relatorios/mg_sicom_explorar.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:6000])
