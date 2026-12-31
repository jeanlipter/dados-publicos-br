import os, runpy
os.environ["SHARD"]="5"; os.environ["LIMITE_MIN"]="120"
runpy.run_path("robos/diario_ba_plat.py", run_name="__main__")
