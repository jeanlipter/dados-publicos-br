import requests, json
UA={"User-Agent":"Mozilla/5.0 (pesquisa transparencia)"}
B="https://apidadosabertos.tce.rn.gov.br/api/"
out=["# RN — amostra 2\n"]
lst=requests.get(B+"InformacoesBasicasApi/JurisdicionadosTCE/Json",headers=UA,timeout=300).json()
pref=[x for x in lst if x["nomeOrgao"].upper().startswith("PREFEITURA")]
out.append(f"prefeituras na lista: {len(pref)}")
for x in pref[:3]:
    for ano in (2023,2024,2025):
        for f in ("Json","Csv"):
            e=requests.get(B+f"EmpenhosLiquidacoesPagamentosApi/Empenhos/{f}/{ano}/{x['identificadorUnidade']}",headers=UA,timeout=600)
            out.append(f"- {x['nomeOrgao']} {ano} {f}: {e.status_code} {len(e.content):,} · {e.text[:300]!r}")
    c=requests.get(B+f"ContratosApi/Contratos/Json/{x['identificadorUnidade']}/true",headers=UA,timeout=600)
    out.append(f"- contratos {x['nomeOrgao']}: {c.status_code} {len(c.content):,} · {c.text[:300]!r}")
open("relatorios/rn_amostra.md","w").write("\n".join(out)+"\n")
