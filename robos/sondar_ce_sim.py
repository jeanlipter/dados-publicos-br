# Sonda 3 TCE-CE SIM: lê o openapi e lista, por rota, os campos de resposta (procura valor e fonte de recurso)
import requests, yaml, json
B = "https://api-dados-abertos.tce.ce.gov.br/sim"
d = yaml.safe_load(requests.get(f"{B}/openapi_prod.yaml", timeout=120).text)
sch = d.get("components", {}).get("schemas", {}) or d.get("definitions", {})
def props(ref):
    if not isinstance(ref, dict): return []
    if "$ref" in ref: return props(sch.get(ref["$ref"].split("/")[-1], {}))
    if "properties" in ref:
        out = list(ref["properties"].keys())
        for v in ref["properties"].values():
            if isinstance(v, dict) and (v.get("type") == "array" or "$ref" in v):
                inner = props(v.get("items", v))
                if inner: out.append(inner)
        return out
    if "items" in ref: return props(ref["items"])
    for k in ("allOf", "oneOf", "anyOf"):
        if k in ref: return sum((props(x) for x in ref[k]), [])
    return []
out = ["# TCE-CE SIM — campos de resposta por rota\n"]
for path, ops in d.get("paths", {}).items():
    g = ops.get("get", {})
    r = g.get("responses", {}).get("200", {})
    c = r.get("content", {}) or {"x": {"schema": r.get("schema", {})}}
    sc = next(iter(c.values())).get("schema", {})
    f = json.dumps(props(sc), ensure_ascii=False)
    out.append(f"- {path}: {f[:900]}")
open("relatorios/sondar_ce_sim3.md", "w").write("\n".join(out))
