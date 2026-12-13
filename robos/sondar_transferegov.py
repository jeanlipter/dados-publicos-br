"""Abre os arquivos principais do Transferegov e mostra colunas, linhas e somas (sem dados pessoais)."""
import io, re, zipfile, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
B = "https://api-publica.transferegov.gestao.gov.br/downloads/dadosgov/"
ARQ = ["siconv_convenio", "siconv_proposta", "siconv_emenda", "siconv_ingresso_contrapartida", "siconv_desembolso",
       "siconv_pagamento", "siconv_obtv_convenente", "siconv_licitacao", "siconv_contrato", "siconv_empenho", "siconv_dados_obrasgov_geral"]
out = ["# Estrutura dos arquivos do Transferegov\n"]
for a in ARQ:
    try:
        z = zipfile.ZipFile(io.BytesIO(requests.get(B + a + ".zip", headers=UA, timeout=900).content))
        for info in z.infolist():
            if not info.filename.lower().endswith(".csv"): continue
            df = pd.read_csv(z.open(info), sep=";", dtype=str, encoding="utf-8", encoding_errors="replace", low_memory=False)
            out.append(f"\n## {a} / {info.filename} — {len(df):,} linhas\n")
            out.append("Colunas: " + ", ".join(df.columns))
            for c in df.columns:
                if re.search(r"^(VL_|VALOR)", c, re.I):
                    v = pd.to_numeric(df[c].str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce")
                    out.append(f"- soma {c}: R$ {v.sum():,.2f} · vazios {v.isna().sum():,}")
            for c in df.columns:
                if re.search(r"^(SIT_|SITUACAO|MODALIDADE|TIPO|ANO_|ANO$|MES)", c, re.I) and df[c].nunique() < 40:
                    out.append(f"- {c}: " + "; ".join(f"{k} ({n:,})" for k, n in df[c].value_counts().head(15).items()))
            ex = df.head(1).T[0].map(lambda s: str(s)[:60])
            ex = ex[[not re.search(r"CPF|NOME|NM_|TELEFONE|EMAIL|ENDERECO", c, re.I) for c in ex.index]]
            out.append("Exemplo (sem dados pessoais): " + " | ".join(f"{k}={v}" for k, v in ex.items()))
    except Exception as e:
        out.append(f"\n## {a}: {type(e).__name__}: {e}")
open("relatorios/transferegov_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:3000])
