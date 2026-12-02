"""Infographic + animation for mesh-routing-sim. Animation: one seeded topology from the repo's own make_topology; hop-count path vs ETX path."""
import os, sys, csv, heapq, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "src"))
from media_kit import *
from mesh.sim import Config, make_topology
FIG = os.path.join(HERE, "..", "figures"); RES = os.path.join(HERE, "..", "results")
rows = list(csv.DictReader(open(os.path.join(RES, "mesh.csv"))))
mean = lambda lab, col: float(np.mean([float(r[col]) for r in rows if r["label"] == lab]))


def info():
    infographic(os.path.join(FIG, "infographic.png"), kicker="mesh-routing-sim  |  wireless sensor networks",
        title="A shorter route is not always a better route when every hop can fail",
        story="Choosing a road by counting junctions ignores the potholes. In a low-power radio mesh, the route with the fewest hops often uses weak links that need many retries, which wastes battery and drops packets. "
              "This simulator compares four ways of choosing routes on the same 50-node networks.",
        steps=[("Scatter 50 sensors", "Nodes are placed at random, links get a delivery probability that falls with distance, and a sink collects data."),
               ("Pick routes four ways", "Flooding, fewest hops, expected transmissions (ETX) and an energy-aware tree."),
               ("Run until batteries die", "Measure delivery, energy per delivered packet and when the first node dies, over 20 seeds.")],
        stats=[(f"{mean('etx|fail=0.0','pdr')*100:.0f}% vs {mean('hop|fail=0.0','pdr')*100:.0f}%", "packets delivered with ETX routing vs fewest-hop routing"),
               (f"{mean('flood|fail=0.0','energy_per_delivered')/mean('etx|fail=0.0','energy_per_delivered'):.0f}x", "more energy per delivered packet for flooding than for ETX"),
               (f"{mean('etx|refresh=25','pdr')*100:.0f}% to {mean('etx|refresh=1000','pdr')*100:.0f}%", "ETX delivery as route refresh slows from every 25 to every 1000 ticks")],
        caveat="A simplified radio model: no MAC contention or collisions, static symmetric links, and an energy model with only a few cost terms. The next step is re-running the scenarios in ns-3 or Cooja and comparing.",
        accent="green", repo="github.com/olamida/mesh-routing-sim")


def paths(prr):
    n = len(prr); sink = 0
    def dijk(w):
        d = np.full(n, np.inf); d[sink] = 0; prev = [-1] * n; q = [(0, sink)]
        while q:
            du, u = heapq.heappop(q)
            if du > d[u]: continue
            for v in range(n):
                if prr[u, v] > 0 and du + w(u, v) < d[v]:
                    d[v] = du + w(u, v); prev[v] = u; heapq.heappush(q, (d[v], v))
        return d, prev
    dh, ph = dijk(lambda u, v: 1.0); de, pe = dijk(lambda u, v: 1.0 / prr[u, v])
    far = int(np.argmax(np.where(np.isfinite(dh), dh, -1)))
    def trace(prev, s):
        p = [s]
        while p[-1] != sink: p.append(prev[p[-1]])
        return p
    return trace(ph, far), trace(pe, far)


def anim():
    cfg = Config(seed=3); pos, prr = make_topology(cfg)
    ph, pe = paths(prr); et = lambda p: sum(1 / prr[p[i], p[i + 1]] for i in range(len(p) - 1))
    fig, _, _ = stage(10.4, 5.6, "Two ways to choose a route", "One seeded 50-node mesh (seed 3). Line thickness = how reliable the link is.")
    axs = [fig.add_axes([0.04, 0.14, 0.44, 0.60]), fig.add_axes([0.52, 0.14, 0.44, 0.60])]
    names = [("Fewest hops", ph, ACC["coral"]), ("Expected transmissions (ETX)", pe, ACC["teal"])]
    dots = []
    for ax, (nm, p, c) in zip(axs, names):
        ax.set_xlim(-4, 104); ax.set_ylim(-4, 104); ax.set_aspect("equal"); ax.axis("off"); ax.set_title(nm, loc="left", fontsize=12, fontweight="bold")
        for i in range(len(pos)):
            for j in range(i + 1, len(pos)):
                if prr[i, j] > 0: ax.plot(pos[[i, j], 0], pos[[i, j], 1], color="#cfc8b8", lw=0.4 + 2.2 * prr[i, j], alpha=0.8, zorder=1)
        ax.scatter(pos[:, 0], pos[:, 1], s=14, color="#8a8f9c", zorder=2)
        ax.plot(pos[p, 0], pos[p, 1], color=c, lw=3, zorder=3, alpha=0.9)
        ax.scatter(pos[0, 0], pos[0, 1], marker="*", s=260, color=ACC["amber"], zorder=5); ax.scatter(pos[p[0], 0], pos[p[0], 1], s=90, color=INK, zorder=5)
        ax.text(2, -2, f"{len(p)-1} hops, about {et(p):.1f} transmissions per delivery", fontsize=10, color=c, fontweight="bold")
        (d,) = ax.plot([], [], "o", ms=11, color="white", mec=c, mew=3, zorder=6); dots.append((d, p))
    ct = caption(fig, "Packet from the farthest sensor to the sink (star). The shorter path leans on weak links and pays in retries.")
    n = 72
    def upd(i):
        for d, p in dots:
            u = (i % 48) / 47 * (len(p) - 1) if i < 48 else len(p) - 1; k = min(int(u), len(p) - 2); f = u - k
            a, b = pos[p[k]], pos[p[k + 1]]; d.set_data([a[0] + (b[0] - a[0]) * f], [a[1] + (b[1] - a[1]) * f])
    print("gif", render_gif(fig, upd, n, os.path.join(FIG, "anim_routes.gif"), fps=14, colors=64, hold_last=12))
if __name__ == "__main__": info(); anim()
