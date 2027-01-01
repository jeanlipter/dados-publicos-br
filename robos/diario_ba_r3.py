import os, runpy
os.environ.update(SHARD="11", LIMITE_MIN="130", PULAR="900")
runpy.run_path("robos/diario_ba_plat.py", run_name="__main__")
