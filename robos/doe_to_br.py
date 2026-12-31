# Roda o coletor do DOE-TO na maquina de Sao Paulo (o site nao responde de fora do Brasil). Processos conforme a memoria livre.
import sys, os, multiprocessing as mp
sys.path.insert(0, "robos")
from doe_to_comum import rodar
if __name__ == "__main__":
    livre = next(int(l.split()[1]) for l in open("/proc/meminfo") if l.startswith("MemAvailable")) // 1024
    n = max(1, min(4, livre // 700, (os.cpu_count() or 1) * 2))
    print("memoria livre MB:", livre, "processos:", n, flush=True)
    ps = [mp.Process(target=rodar, args=(p, n), kwargs={"minutos": 110}) for p in range(n)]
    for p in ps: p.start()
    for p in ps: p.join()
