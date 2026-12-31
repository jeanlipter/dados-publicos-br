# Dois planos com extrato idêntico usam a mesma conta? Imprime só sim/não (nunca número de banco, agência ou conta).
import json, hashlib, requests
B="https://especiais.transferegov.sistema.gov.br/maisbrasil-transferencia-especial-backend/api/public"
H={"User-Agent":"Mozilla/5.0 (pesquisa transparencia)"}
out=[]
for a,b in json.load(open("docs/pares_extrato_igual.json")):
    r=[]
    for p in (a,b):
        c=requests.get(f"{B}/extrato-bancario/contas",params={"planoAcaoId":p},headers=H,timeout=90).json()
        r.append({hashlib.sha1(json.dumps({k:v for k,v in x.items() if k not in ("id","planoAcaoId","idPlanoAcao")},sort_keys=True,default=str).encode()).hexdigest() for x in c})
        chaves=sorted(c[0]) if c else []
    out.append(f"{a} x {b}: contas {len(r[0])}/{len(r[1])} · em comum {len(r[0]&r[1])} · campos {chaves}")
open("relatorios/sondar_conta_compartilhada.md","w").write("\n".join(out))
