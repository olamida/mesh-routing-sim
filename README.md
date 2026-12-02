# mesh-routing-sim

![ci](https://github.com/olamida/mesh-routing-sim/actions/workflows/ci.yml/badge.svg)

**Question:** in a lossy low-power wireless mesh (Thread / Zigbee / Wi-SUN style), how do routing choices trade
delivery ratio, energy and network lifetime, and how much does route-refresh delay matter when nodes fail?
Simulation only, pure Python + NumPy.

![results](figures/fig_mesh.png)

## At a glance

![Infographic summarising the mesh-routing-sim results](figures/infographic.png)

![Animation: One seeded 50-node mesh (seed 3): hop-count versus reliability-aware route choice.](figures/anim_routes.gif)

*One seeded 50-node mesh (seed 3): hop-count versus reliability-aware route choice. Regenerate with `python experiments/make_media.py`.*

## Research context

**Problem.** Low-power wireless meshes (smart metering, street lighting, agricultural and industrial sensing) must deliver data over lossy links on limited batteries. The routing metric decides both delivery and *which nodes die first*, and dying relays create coverage holes. **Decision it informs:** which route metric and refresh interval to configure, and whether energy-awareness is worth its complexity.

**Published methods this repository implements or compares.**
* **Expected transmission count (ETX)** (De Couto et al. 2003): the metric behind most modern low-power routing; **RPL** (RFC 6550) is the IETF protocol whose objective functions use such metrics.
* **Hop-count trees** and **controlled flooding** as the classical baselines; an **energy-aware ETX** variant (ETX divided by the parent's residual energy) is this repository's own simple heuristic, with no novelty claimed.
* Route-refresh delay under node failures as a robustness study.

**Industry tools this maps to (next steps, not used here).** Contiki-NG with Cooja (real RPL, instruction-level firmware), OpenThread/Zephyr, ns-3 for larger topologies, FIT IoT-LAB testbeds. The natural next step is to re-run the same scenarios in Cooja or ns-3 and compare. None is used here.

**Open research questions.**
* Do the ETX and energy-aware rankings hold under MAC contention, collisions and duty-cycled latency (ns-3/Cooja)?
* How do bursty and time-varying links, instead of static symmetric ones, change the benefit of energy-awareness?
* How does the tree-refresh cost (control traffic) trade against the delivery gain seen in the refresh sweep?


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

## References

1. De Couto, D. S. J., Aguayo, D., Bicket, J. and Morris, R. (2003). A high-throughput path metric for multi-hop wireless routing. *ACM MobiCom 2003*.
2. Winter, T. (ed.) et al. (2012). RPL: IPv6 routing protocol for low-power and lossy networks. IETF RFC 6550. https://www.rfc-editor.org/info/rfc6550
