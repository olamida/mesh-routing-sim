"""20 seeds per cell (battery size chosen on seeds 1000-1003, reported seeds 0-19)."""
import csv, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from mesh import Config, make_topology, run, POLICIES
OUT = os.path.join(os.path.dirname(__file__), "..", "results"); os.makedirs(OUT, exist_ok=True)
SEEDS = 4 if "--quick" in sys.argv else 20
rows = []
def go(exp, label, **kw):
    for s in range(SEEDS):
        cfg = Config(seed=s, **kw)
        r = run(cfg)
        rows.append(dict(exp=exp, label=label, seed=s, pdr=r.pdr, energy_per_delivered=r.energy_per_delivered,
                         first_death=r.first_death, dead_by_energy=r.dead_by_energy, mean_hops=r.mean_hops))
for pol in POLICIES:
    for ff in (0.0, 0.2):
        go("policy", f"{pol}|fail={ff}", policy=pol, fail_frac=ff)
    print(pol, flush=True)
for rf in (25, 100, 200, 500, 1000):
    go("refresh", f"etx|refresh={rf}", policy="etx", fail_frac=0.3, refresh=rf)
dest = f"{OUT}/{'quick' if SEEDS == 4 else 'mesh'}.csv"
with open(dest, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
