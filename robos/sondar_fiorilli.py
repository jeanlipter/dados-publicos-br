"""Fiorilli (SCPI): testa a area oficial de dados abertos em JSON (uso livre, sem cadastro) nas prefeituras do AP."""
import re, json, requests
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
BASES = {"SANTANA": "http://contabil.siaficsantana.net/transparencia", "AMAPA": "http://contabil.siaficamapa.net/transparencia"}
out = ["# Fiorilli — dados abertos JSON\n"]
for cid, b in BASES.items():
    r = requests.get(b + "/", headers=H, timeout=40)
    ents = re.findall(r'<option[^>]*value="([^"]+)"[^>]*>([^<]+)</option>', r.text)
    out.append(f"\n## {cid}\nEntidades no seletor: {ents[:15]}")
    for emp in sorted({e[0] for e in ents if e[0].isdigit()})[:6]:
        for lst, extra in [("EmendasImpositivasArt166A", ""), ("DespesasGerais", "&DiaInicioPeriodo=01&MesInicialPeriodo=01&DiaFinalPeriodo=31&MesFinalPeriodo=01&Ano=2025&MostrarFornecedor=True&UFParaFiltroCOVID=&MostrarCNPJFornecedor=True&ApenasIDEmpenho=False")]:
            pasta = "Transferencias" if "Emendas" in lst else "Despesas"
            u = f"{b}/VersaoJson/{pasta}/?ConectarExercicio=2025&Listagem={lst}&Empresa={emp}&MostraDadosConsolidado=False{extra}"
            try:
                x = requests.get(u, headers=H, timeout=90)
                j = x.json() if x.text.strip()[:1] in "[{" else None
                n = len(j) if isinstance(j, list) else (len(next(iter(j.values()))) if isinstance(j, dict) and j and isinstance(next(iter(j.values())), list) else "?")
                amostra = json.dumps(j[0] if isinstance(j, list) and j else j, ensure_ascii=False)[:700] if j else x.text[:200]
                amostra = re.sub(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)", "CPF-oculto", amostra)
                out.append(f"- Empresa={emp} {lst}: HTTP {x.status_code}, registros={n}\n  amostra: {amostra}")
            except Exception as e:
                out.append(f"- Empresa={emp} {lst}: erro {e}")
open("relatorios/sondar_fiorilli.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
