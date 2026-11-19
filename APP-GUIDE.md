# APP-GUIDE — mesh-routing-sim

**Question:** How do routing metrics trade delivery, energy and network lifetime in a lossy low-power mesh?

**One-line summary:** Packet-level simulator comparing flooding, hop count, ETX and energy-aware trees in a static 50-node mesh.

This guide records what the application/project has already done and what is still
to be done. It is the session-to-session entry point: read this first, then
`USER-GUIDE.md` to run it, `SYSTEM-DOCUMENTATION.md` to change it, and
`PENDING-TASKS.md` for the live work ledger.

## Work already executed

- Generated connected 50-node topologies with a distance-dependent packet reception ratio and a central sink.
- Implemented controlled flooding and three tree policies (hop count, ETX, energy-aware ETX) with up to 3 retries per hop and periodic tree rebuilds.
- Added battery accounting, node failures and route-refresh delay experiments; results in `results/mesh.csv` and `results/summary.md`.
- Ran 20-seed comparisons for policy, failure fraction and refresh interval.
- Wrote 10 tests (connectivity, delivery on perfect links, energy accounting, tree validity, dead-node avoidance, determinism).
- Added optional per-refresh recording and rendered `figures/demo_routing.gif` from a recorded energy-aware run.

## Work to be executed (next)

- Re-run the same scenarios in ns-3 or Cooja and compare with this abstract model.
- Add MAC contention, collisions, queueing and duty-cycled latency.
- Use realistic (non-uniform) topology and asymmetric links.
- Model an actual RPL/Thread MLE/Wi-SUN implementation rather than isolated metrics.

## High-level flow

1. Configure a seeded scenario / task set / signal.
2. Run the simulator or experiment script in this repository.
3. Metrics are written to `results/`; figures to `figures/`.
4. The animation in `figures/demo_routing.gif` is rendered from the same simulator state.

## Commands at a glance

| Purpose | Command |
|---|---|
| Install | `pip install -r requirements.txt` |
| Verify | `PYTHONPATH=src python -m pytest -q tests` |
| Experiments | `python experiments/run_experiments.py && python experiments/summarize.py && python experiments/make_figures.py` |
| Animation | `python experiments/make_animation.py` |

## Where this connects

Networks counterpart to `iot-energy-lab` and communication model discussion in `stc-corridors`.

## Honesty notes

All numbers quoted in this repository come from files under `results/`.
Simulation-only results are not hardware measurements, and the documented
limitations in `README.md` are part of the deliverable.
