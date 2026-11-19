"""Render the energy-aware routing run as an animation.

Run from the repository root:
    PYTHONPATH=src python experiments/make_animation.py

Topology, tree parents, energy and delivery counts come from ``mesh.sim.run``
with ``Config(record=True)``.  Node colour is the remaining battery (abstract
units used by the simulator); grey nodes are dead.
"""
from __future__ import annotations

import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.collections import LineCollection

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from mesh.sim import Config, make_topology, run  # noqa: E402


def main() -> None:
    cfg = Config(policy="energy", horizon=1200, seed=0, record=True)
    topo = make_topology(cfg)
    result = run(cfg, topo=topo)
    trace = result.trace
    assert trace is not None
    pos, prr = topo

    fig, ax = plt.subplots(figsize=(6.0, 6.0))
    edges = [(pos[u], pos[v]) for u in range(cfg.n) for v in range(cfg.n)
             if u < v and prr[u, v] > 0]
    ax.add_collection(LineCollection(edges, colors="#DCDCD8", lw=0.5, zorder=1))
    (tree_lines,) = ax.plot([], [], color="#0072B2", lw=1.0, alpha=0.8, zorder=2)
    scatter = ax.scatter(pos[:, 0], pos[:, 1], s=55, c=np.full(cfg.n, cfg.battery),
                         cmap="viridis", vmin=0, vmax=cfg.battery,
                         edgecolors="black", linewidths=0.3, zorder=3)
    ax.plot(pos[0, 0], pos[0, 1], marker="s", ms=11, mfc="none", mec="black", mew=1.5)
    ax.set_xlim(-5, cfg.area + 5); ax.set_ylim(-5, cfg.area + 5)
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    title = ax.set_title("", fontsize=11, loc="left")
    cb = fig.colorbar(scatter, ax=ax, fraction=0.046, pad=0.04)
    cb.set_label("residual energy (abstract units)")

    def frame(k):
        snap = trace[k]
        e = snap["energy"].copy()
        e[0] = cfg.battery
        scatter.set_array(np.clip(e, 0, cfg.battery))
        parent = snap["parent"]
        xs, ys = [], []
        if parent is not None:
            for u in range(1, cfg.n):
                p = int(parent[u])
                if p >= 0 and snap["alive"][u] and snap["alive"][p]:
                    xs += [pos[u, 0], pos[p, 0], np.nan]
                    ys += [pos[u, 1], pos[p, 1], np.nan]
        tree_lines.set_data(xs, ys)
        gen = max(1, snap["generated"])
        title.set_text(f"energy-aware ETX   t = {snap['t']:4d}   "
                       f"delivered {snap['delivered']}/{gen}   "
                       f"dead {int((~snap['alive']).sum())}")
        return scatter, tree_lines

    out = os.path.join(ROOT, "figures", "demo_routing.gif")
    anim = FuncAnimation(fig, frame, frames=range(len(trace)), blit=False)
    anim.save(out, writer=PillowWriter(fps=8), dpi=80)
    plt.close(fig)
    print(f"wrote {out}")
    print(f"PDR={result.pdr:.3f} first_death={result.first_death} frames={len(trace)}")


if __name__ == "__main__":
    main()
