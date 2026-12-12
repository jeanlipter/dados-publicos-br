"""Regras comuns: ligação de cidades entre bases."""
import re, unicodedata

UFS = {"ACRE":"AC","ALAGOAS":"AL","AMAPA":"AP","AMAZONAS":"AM","BAHIA":"BA","CEARA":"CE","DISTRITO FEDERAL":"DF",
       "ESPIRITO SANTO":"ES","GOIAS":"GO","MARANHAO":"MA","MATO GROSSO":"MT","MATO GROSSO DO SUL":"MS","MINAS GERAIS":"MG",
       "PARA":"PA","PARAIBA":"PB","PARANA":"PR","PERNAMBUCO":"PE","PIAUI":"PI","RIO DE JANEIRO":"RJ","RIO GRANDE DO NORTE":"RN",
       "RIO GRANDE DO SUL":"RS","RONDONIA":"RO","RORAIMA":"RR","SANTA CATARINA":"SC","SAO PAULO":"SP","SERGIPE":"SE","TOCANTINS":"TO"}

def sem_acento(x):
    return " ".join(unicodedata.normalize("NFKD", str(x)).encode("ascii", "ignore").decode().upper().split())

def sigla(uf):
    u = sem_acento(uf)
    return u if len(u) == 2 else UFS.get(u, u)

# mesma cidade escrita de jeitos diferentes nas bases (nome antigo ou grafia) -> nome usado nos repasses
APELIDOS = {"SP|EMBU": "SP|EMBU DAS ARTES", "RJ|PARATY": "RJ|PARATI", "TO|COUTO MAGALHAES": "TO|COUTO DE MAGALHAES",
            "TO|SAO VALERIO": "TO|SAO VALERIO DA NATIVIDADE", "PE|LAGOA DE ITAENGA": "PE|LAGOA DO ITAENGA",
            "PE|BELEM DO SAO FRANCISCO": "PE|BELEM DE SAO FRANCISCO", "RN|AUGUSTO SEVERO": "RN|CAMPO GRANDE",
            "PB|SAO DOMINGOS": "PB|SAO DOMINGOS DE POMBAL", "RN|PRESIDENTE JUSCELINO": "RN|SERRA CAIADA"}

def chave(uf, nome):
    n = unicodedata.normalize("NFKD", str(nome)).encode("ascii", "ignore").decode().upper()
    n = re.sub(r"[^A-Z ]", " ", n)
    k = f"{sigla(uf)}|{' '.join(n.split())}"
    return APELIDOS.get(k, k)
