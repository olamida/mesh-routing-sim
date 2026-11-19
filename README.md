# mesh-routing-sim

![ci](https://github.com/olamida/mesh-routing-sim/actions/workflows/ci.yml/badge.svg)


**Question:** in a lossy low-power wireless mesh (Thread / Zigbee / Wi-SUN style), how do routing choices trade
delivery ratio, energy and network lifetime, and how much does route-refresh delay matter when nodes fail?
Simulation only, pure Python + NumPy.

![results](figures/fig_mesh.png)

## Model
50 nodes in a 100 x 100 m square, sink at the centre; link reception ratio falls smoothly with distance
(links under 10% are dropped). Each node sends one packet every 100 ticks over 4000 ticks. Per hop: up to 3 retries.
Energy: 1 unit per transmission attempt, 0.8 per reception, 1200 units per node (the sink is unlimited).
Policies: `flood` (controlled flooding, no acks, TTL 12), `hop` (shortest tree by hop count), `etx` (min expected
transmissions), `energy` (ETX divided by the parent's residual energy). Trees are rebuilt every `refresh` ticks.

## Results (20 seeds, mean ± 95% CI; `results/summary.md`)
| policy (no failures) | PDR | energy / delivered packet | first battery death (tick) |
|---|---|---|---|
| flood | 0.33 ± 0.03 | 151 ± 17 | 406 ± 26 |
| hop | 0.55 ± 0.04 | 11.2 ± 1.5 | 3450 ± 282 |
| etx | 0.83 ± 0.05 | 9.0 ± 1.2 | 3027 ± 324 |
| energy-aware | 0.82 ± 0.05 | 9.3 ± 1.4 | **3804 ± 201** |

1. **Flooding collapses the network** in this model: ~30 of 49 nodes are out of battery by the end and first death comes after ~400 ticks.
2. **Hop count picks long, weak links** and loses almost half the packets (0.55) even with retries; ETX fixes that (0.83) while spending *less* energy per delivered packet.
3. **Energy-aware ETX delays the first battery death** (3804 vs 3027 ticks, intervals do not overlap) at about the same delivery ratio (0.82 vs 0.83) and ~3% more energy per delivered packet.
4. **Route-refresh delay under 30% node failures:** PDR goes from 0.81 (refresh every 25 ticks) to 0.74 (every 1000). The trend is monotone but neighbouring cells' intervals overlap (± 0.05); I treat it as suggestive, not proven.
5. 20% node failures cost only ~2 points of PDR, because tree rebuilds route around dead nodes and dead sources stop generating traffic (not counted as losses).

## Limitations
* No MAC contention, collisions, queueing or duty-cycled latency; those would hit flooding and busy relays even harder.
* Abstract energy units; link model is symmetric and static; random uniform topology.
* Battery size (1200) was chosen on separate seeds (1000-1003) so that trees and flooding both show deaths within the horizon; conclusions on absolute lifetime depend on it.
* Not a re-implementation of RPL, Thread MLE or Wi-SUN; it isolates the routing-metric question. Natural next step: re-run the same scenarios in ns-3 or Cooja and compare.

## Reproduce
```bash
pip install numpy matplotlib pytest
PYTHONPATH=src python -m pytest -q tests          # 10 passed
python experiments/run_experiments.py && python experiments/summarize.py && python experiments/make_figures.py
```
MIT licensed.


## Simulated animation

[![Energy-aware routing, residual energy and parent tree](figures/demo_routing.gif)](figures/demo_routing.gif)

*Energy-aware routing, residual energy and parent tree. Regenerate with `python experiments/make_animation.py`; the frames are produced by this project's own simulator.*


## How this connects

Networks counterpart to [`iot-energy-lab`](https://github.com/olamida/iot-energy-lab) and the communication model discussion in [`stc-corridors`](https://github.com/olamida/stc-corridors).

## Portfolio documentation

- [`APP-GUIDE.md`](APP-GUIDE.md) — work executed and work still to do.
- [`USER-GUIDE.md`](USER-GUIDE.md) — end-user manual.
- [`PENDING-TASKS.md`](PENDING-TASKS.md) — AI session-continuity ledger.
- [`SYSTEM-DOCUMENTATION.md`](SYSTEM-DOCUMENTATION.md) — developer/architecture reference.
