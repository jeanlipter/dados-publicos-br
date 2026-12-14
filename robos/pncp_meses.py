"""Imprime os meses AAAAMM de um lote do PNCP (variável LOTE = AAAA-MM-DD:AAAA-MM-DD)."""
import os
a, b = os.environ["LOTE"].split(":")
y, m = int(a[:4]), int(a[5:7]); fy, fm = int(b[:4]), int(b[5:7]); out = []
while (y, m) <= (fy, fm):
    out.append(f"{y}{m:02d}"); m += 1
    if m > 12: y, m = y + 1, 1
print(" ".join(out))
