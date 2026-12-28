import os, runpy
os.environ["DOU_TESTE"] = "1"
runpy.run_path("robos/dou_contratos.py", run_name="__main__")
