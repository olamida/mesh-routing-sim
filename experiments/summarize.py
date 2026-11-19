import csv, collections, math, os, statistics as st
R = os.path.join(os.path.dirname(__file__), "..", "results")
d = collections.defaultdict(list)
for r in csv.DictReader(open(f"{R}/mesh.csv")): d[(r["exp"], r["label"])].append(r)
def f(v, c):
    x = [float(r[c]) for r in v]; return f"{st.mean(x):.2f} ± {1.96*st.stdev(x)/math.sqrt(len(x)):.2f}"
out = ["| experiment | config | PDR | energy per delivered packet | first battery death (tick) | nodes dead by energy |", "|---|---|---|---|---|---|"]
for (e, l), v in d.items():
    out.append(f"| {e} | {l} | {f(v,'pdr')} | {f(v,'energy_per_delivered')} | {f(v,'first_death')} | {f(v,'dead_by_energy')} |")
open(f"{R}/summary.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
