import os, runpy
os.environ["UFS"] = "BA,PE,PB,RN,CE,AL,SE,GO,MT,MS,MG,ES,PR,SC,RS,SP,RJ"
os.environ["SUF"] = "_resto"
runpy.run_path("robos/fornecedores_scpi.py", run_name="__main__")
