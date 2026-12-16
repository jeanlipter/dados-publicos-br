"""Alguns sites do governo nao enviam o certificado intermediario. Este modulo busca o intermediario
pelo endereco que o proprio certificado indica (AIA) e monta um pacote de certificados confiavel,
sem desligar a verificacao de seguranca. Uso aprovado pelo Jean em 16/12/2026 para dadosabertos.tce.mg.gov.br."""
import os, re, socket, ssl, subprocess, tempfile, certifi, requests

def para_pem(c):
    """Converte o que veio (PEM, DER ou PKCS#7) em texto PEM; usa o openssl, que entende os tres."""
    if b"BEGIN CERTIFICATE" in c and b"PKCS7" not in c:
        return c.decode(errors="ignore")
    for args in (["x509", "-inform", "DER"], ["pkcs7", "-inform", "DER", "-print_certs"], ["pkcs7", "-print_certs"]):
        r = subprocess.run(["openssl", *args], input=c, capture_output=True)
        if r.returncode == 0 and b"BEGIN CERTIFICATE" in r.stdout:
            return r.stdout.decode()
    return ""

def pacote_para(host, porta=443):
    destino = os.path.join(tempfile.gettempdir(), f"cadeia2_{host}.pem")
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
        p = para_pem(c)
        print("intermediario:", url, "->", "ok" if p else "nao convertido", flush=True)
        if not p:
            break
        extras.append(p)
        t2 = subprocess.run(["openssl", "x509", "-noout", "-text"], input=p, capture_output=True, text=True).stdout
        url = (re.findall(r"CA Issuers - URI:(\S+)", t2) or [None])[0]
    with open(destino, "w") as f:
        f.write(open(certifi.where()).read() + "\n" + "\n".join(extras))
    return destino
