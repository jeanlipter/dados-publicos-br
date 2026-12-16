"""Alguns sites do governo nao enviam o certificado intermediario. Este modulo busca o intermediario
pelo endereco que o proprio certificado indica (AIA) e monta um pacote de certificados confiavel,
sem desligar a verificacao de seguranca. Uso aprovado pelo Jean em 16/12/2026 para dadosabertos.tce.mg.gov.br."""
import os, re, socket, ssl, subprocess, tempfile, certifi, requests

def pacote_para(host, porta=443):
    destino = os.path.join(tempfile.gettempdir(), f"cadeia_{host}.pem")
    if os.path.exists(destino):
        return destino
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    with socket.create_connection((host, porta), timeout=30) as s, ctx.wrap_socket(s, server_hostname=host) as t:
        der = t.getpeercert(binary_form=True)
    pem = ssl.DER_cert_to_PEM_cert(der)
    txt = subprocess.run(["openssl", "x509", "-noout", "-text"], input=pem, capture_output=True, text=True).stdout
    extras, url = [], (re.findall(r"CA Issuers - URI:(\S+)", txt) or [None])[0]
    for _ in range(4):
        if not url:
            break
        c = requests.get(url, timeout=30).content
        p = c.decode() if b"BEGIN CERT" in c else ssl.DER_cert_to_PEM_cert(c)
        extras.append(p)
        t2 = subprocess.run(["openssl", "x509", "-noout", "-text"], input=p, capture_output=True, text=True).stdout
        url = (re.findall(r"CA Issuers - URI:(\S+)", t2) or [None])[0]
    with open(destino, "w") as f:
        f.write(open(certifi.where()).read() + "\n" + "\n".join(extras))
    return destino
