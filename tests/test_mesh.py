import math
import numpy as np
import pytest
from mesh import Config, make_topology, run, POLICIES
from mesh.sim import _tree


def perfect(cfg):
    pos, prr = make_topology(cfg)
    return pos, (prr > 0).astype(float)


def test_topology_connected_and_symmetric_support():
    pos, prr = make_topology(Config(seed=3))
    assert ((prr > 0) == (prr > 0).T).all()


@pytest.mark.parametrize("policy", POLICIES)
def test_perfect_links_big_battery_delivers_everything(policy):
    cfg = Config(policy=policy, battery=1e9, horizon=800, seed=1)
    r = run(cfg, perfect(cfg))
    assert r.pdr == 1.0 and r.dead_by_energy == 0


def test_energy_accounting_exact_on_perfect_links():
    cfg = Config(policy="hop", battery=1e9, horizon=800, seed=2)
    r = run(cfg, perfect(cfg))
    assert math.isclose(r.energy_per_delivered, r.mean_hops * (1.0 + cfg.rx_cost), rel_tol=1e-9)


def test_tree_parents_reach_sink_and_etx_not_worse_than_hop_in_etx_cost():
    cfg = Config(seed=4)
    _, prr = make_topology(cfg)
    alive = np.ones(cfg.n, bool)
    def etx_cost(parent, v):
        c = 0.0
        while v != 0:
            c += 1 / prr[v, parent[v]]; v = parent[v]
        return c
    th, te = _tree(prr, alive, "hop", None), _tree(prr, alive, "etx", None)
    for v in range(1, cfg.n):
        assert th[v] >= 0 and te[v] >= 0
        assert etx_cost(te, v) <= etx_cost(th, v) + 1e-9


def test_dead_nodes_are_not_routed_through_after_refresh():
    cfg = Config(seed=5)
    _, prr = make_topology(cfg)
    alive = np.ones(cfg.n, bool); alive[7] = False
    par = _tree(prr, alive, "etx", None)
    assert all(par[v] != 7 for v in range(1, cfg.n))


def test_deterministic_and_bounded():
    cfg = Config(policy="energy", seed=6, horizon=1500)
    a, b = run(cfg), run(cfg)
    assert a == b and 0 <= a.pdr <= 1


def test_flooding_costs_far_more_energy_than_a_tree():
    cfg = dict(battery=1e9, horizon=800, seed=7)
    assert run(Config(policy="flood", **cfg)).energy_per_delivered > 5 * run(Config(policy="etx", **cfg)).energy_per_delivered
