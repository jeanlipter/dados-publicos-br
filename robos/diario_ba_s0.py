import os, runpy
os.environ["SHARD"]="0"; os.environ["LIMITE_MIN"]="40"
runpy.run_path("robos/diario_ba_plat.py", run_name="__main__")
