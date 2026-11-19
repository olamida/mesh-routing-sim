import csv, collections, math, os, statistics as st
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = os.path.dirname(__file__); d = collections.defaultdict(list)
for r in csv.DictReader(open(f"{H}/../results/mesh.csv")): d[(r["exp"], r["label"])].append(r)
fig, ax = plt.subplots(1, 3, figsize=(13, 3.9))
pols = ["flood", "hop", "etx", "energy"]; col = ["#7f8c8d", "#61a5c2", "#2a6f97", "#1b7f5c"]
def ci(v, c): x = [float(r[c]) for r in v]; return st.mean(x), 1.96 * st.stdev(x) / math.sqrt(len(x))
for i, (c, t) in enumerate([("pdr", "Delivery ratio"), ("energy_per_delivered", "Energy per delivered packet (log)"), ("first_death", "First battery death (tick)")]):
    for k, p in enumerate(pols):
        m, e = ci(d[("policy", f"{p}|fail=0.0")], c); ax[i].bar(k, m, yerr=e, color=col[k], capsize=3)
    ax[i].set_xticks(range(4)); ax[i].set_xticklabels(pols); ax[i].set_title(t)
ax[1].set_yscale("log")
plt.tight_layout(); os.makedirs(f"{H}/../figures", exist_ok=True); plt.savefig(f"{H}/../figures/fig_mesh.png", dpi=160)
