"""Packet-level simulation of data collection in a lossy wireless mesh.

Nodes sit in a square; link packet-reception ratio (PRR) falls with distance.
Every node generates a packet every `period` ticks toward the sink (node 0).
Policies:
  flood   controlled flooding: every node rebroadcasts once, no acks, TTL-limited
  hop     shortest-path tree by hop count, per-hop retries (up to `retries`)
  etx     shortest-path tree by expected transmission count (sum of 1/PRR)
  energy  ETX divided by the parent's residual energy fraction (spreads load)
Trees are rebuilt every `refresh` ticks from the nodes alive at that time, so a
failure breaks routes until the next rebuild.

NOT modelled: MAC contention/collisions, queues, duty-cycling latency, link
asymmetry. Energy is in abstract units (1 per TX attempt, `rx_cost` per RX).
"""
from __future__ import annotations
import heapq, math, random
from dataclasses import dataclass
from typing import Dict, List, Tuple
import numpy as np

POLICIES = ("flood", "hop", "etx", "energy")


@dataclass
class Config:
    policy: str = "etx"
    n: int = 50
    area: float = 100.0
    radio_range: float = 28.0
    horizon: int = 4000
    period: int = 100
    retries: int = 3
    battery: float = 1200.0
    rx_cost: float = 0.8
    fail_frac: float = 0.0
    refresh: int = 200
    ttl: int = 12
    seed: int = 0
    record: bool = False          # optional snapshots for the demo animation


@dataclass
class Result:
    generated: int
    delivered: int
    pdr: float
    energy_per_delivered: float
    first_death: float            # tick of first battery death (horizon if none)
    dead_by_energy: int
    mean_hops: float
    trace: Optional[List[dict]] = None   # only populated when Config.record is True


def make_topology(cfg: Config):
    rng = np.random.default_rng(cfg.seed)
    for _ in range(200):
        pos = rng.uniform(0, cfg.area, (cfg.n, 2))
        pos[0] = (cfg.area / 2, cfg.area / 2)
        d = np.hypot(*(pos[:, None, :] - pos[None, :, :]).transpose(2, 0, 1))
        prr = 1.0 / (1.0 + np.exp((d - 0.65 * cfg.radio_range) / (0.1 * cfg.radio_range)))
        prr[d > cfg.radio_range] = 0.0
        prr[prr < 0.1] = 0.0
        np.fill_diagonal(prr, 0.0)
        if _connected(prr):
            return pos, prr
    raise RuntimeError("no connected topology")


def _connected(prr):
    seen, stack = {0}, [0]
    while stack:
        u = stack.pop()
        for v in np.nonzero(prr[u])[0]:
            if v not in seen:
                seen.add(int(v)); stack.append(int(v))
    return len(seen) == len(prr)


def _tree(prr, alive, policy, res_frac):
    """Dijkstra from the sink over alive nodes; returns parent array (-1 = no route)."""
    n = len(prr)
    dist = [math.inf] * n
    parent = [-1] * n
    dist[0] = 0.0
    pq = [(0.0, 0)]
    while pq:
        dnow, v = heapq.heappop(pq)
        if dnow > dist[v]:
            continue
        for u in np.nonzero(prr[:, v])[0]:                # u forwards to v
            u = int(u)
            if not alive[u] or prr[u, v] <= 0:
                continue
            if policy == "hop":
                w = 1.0
            elif policy == "etx":
                w = 1.0 / prr[u, v]
            else:
                w = (1.0 / prr[u, v]) / max(res_frac[v] if v else 1.0, 0.05)
            if dnow + w < dist[u]:
                dist[u] = dnow + w
                parent[u] = v
                heapq.heappush(pq, (dist[u], u))
    return parent


def run(cfg: Config, topo=None) -> Result:
    pos, prr = topo if topo is not None else make_topology(cfg)
    rng = random.Random(cfg.seed)
    n = cfg.n
    energy = np.full(n, float(cfg.battery))
    energy[0] = math.inf
    alive = np.ones(n, dtype=bool)
    fail_at = {}
    for v in rng.sample(range(1, n), int(cfg.fail_frac * (n - 1))):
        fail_at[v] = rng.randint(cfg.horizon // 5, cfg.horizon * 4 // 5)
    phase = [rng.randrange(cfg.period) for _ in range(n)]
    parent = _tree(prr, alive, cfg.policy, energy / cfg.battery) if cfg.policy != "flood" else None
    generated = delivered = 0
    spent = 0.0
    hops_sum = 0
    first_death = float(cfg.horizon)
    dead_energy = 0
    nbrs = [np.nonzero(prr[u])[0] for u in range(n)]
    trace: Optional[List[dict]] = [] if cfg.record else None

    def spend(v, amt):
        nonlocal first_death, dead_energy, spent
        spent += amt
        if v == 0:
            return
        energy[v] -= amt
        if energy[v] <= 0 and alive[v]:
            alive[v] = False
            dead_energy += 1
            first_death = min(first_death, t)

    for t in range(cfg.horizon):
        for v, ft in fail_at.items():
            if ft == t:
                alive[v] = False
        if cfg.policy != "flood" and t % cfg.refresh == 0 and t > 0:
            parent = _tree(prr, alive, cfg.policy, np.clip(energy / cfg.battery, 0, 1))
        for src in range(1, n):
            if (t + phase[src]) % cfg.period != 0 or not alive[src]:
                continue
            generated += 1
            if cfg.policy == "flood":
                have, frontier, got = {src}, [(src, 0)], False
                while frontier:
                    u, h = frontier.pop(0)
                    if not alive[u] or h >= cfg.ttl:
                        continue
                    spend(u, 1.0)
                    for v in nbrs[u]:
                        v = int(v)
                        if not alive[v] or rng.random() >= prr[u, v]:
                            continue
                        spend(v, cfg.rx_cost)
                        if v == 0:
                            if not got:
                                got, hops_sum = True, hops_sum + h + 1
                        elif v not in have:
                            have.add(v); frontier.append((v, h + 1))
                delivered += got
            else:
                u, h, ok = src, 0, True
                while u != 0:
                    p = parent[u]
                    if p < 0 or not alive[u]:
                        ok = False; break
                    got = False
                    for _ in range(cfg.retries + 1):
                        spend(u, 1.0)
                        if not alive[u]:
                            break
                        if alive[p] and rng.random() < prr[u, p]:
                            spend(p, cfg.rx_cost); got = True; break
                    if not got:
                        ok = False; break
                    u, h = p, h + 1
                if ok:
                    delivered += 1; hops_sum += h
        if cfg.record and (t % max(1, cfg.refresh // 4) == 0 or t == cfg.horizon - 1):
            trace.append({"t": t,
                          "energy": energy.copy(),
                          "alive": alive.copy(),
                          "parent": None if parent is None else parent.copy(),
                          "delivered": delivered,
                          "generated": generated})
    return Result(generated, delivered, delivered / max(1, generated),
                  spent / max(1, delivered), first_death, dead_energy,
                  hops_sum / max(1, delivered), trace)
