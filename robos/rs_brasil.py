"""RS pela maquina no Brasil: roda o robo das prefeituras do RS (TCE-RS) so para 2026 primeiro, para medir.
Arquivos grandes demais para o repositorio ficam fora (so o relatorio sobe)."""
import os, glob, runpy, sys
os.environ["ANOS"] = os.environ.get("ANOS") or "2026"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rs_prefeituras.py"), run_name="__main__")
for f in glob.glob("site_dados/rs/*.csv.gz"):
    mb = os.path.getsize(f) / 1e6
    print(f, f"{mb:.1f} MB")
    if mb > 45:
        os.makedirs(os.path.expanduser("~/rs_grande"), exist_ok=True)
        os.replace(f, os.path.expanduser("~/rs_grande/") + os.path.basename(f))
        open("relatorios/rs.md", "a").write(f"\nArquivo {os.path.basename(f)} ({mb:.0f} MB) ficou na maquina, grande demais para o repositorio.\n")
