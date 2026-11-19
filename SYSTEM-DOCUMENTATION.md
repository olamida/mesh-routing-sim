# SYSTEM-DOCUMENTATION — mesh-routing-sim

Deep technical / developer documentation. For running instructions see
`USER-GUIDE.md`; for the work ledger see `PENDING-TASKS.md`.

## 1. Purpose and scope

Packet-level simulator comparing flooding, hop count, ETX and energy-aware trees in a static 50-node mesh.

Research question: **How do routing metrics trade delivery, energy and network lifetime in a lossy low-power mesh?**

This is a simulation study. No hardware measurements, external datasets or
proprietary data are involved. The repository is intentionally small enough to
be read end-to-end by a reviewer in one sitting.

## 2. Architecture

| Component | Responsibility |
|---|---|
| `src/mesh/sim.py` | Topology generator, Dijkstra tree construction, packet forwarding, energy accounting. |
| `experiments/run_experiments.py` | Policy, failure and refresh sweeps. |
| `experiments/summarize.py` | Mean and 95% CI tables. |
| `experiments/make_figures.py` | Figures for the README. |

Dependencies flow one way: configuration/scenario → model/algorithm →
experiment runner → results → figures/animation. The simulator does not read
its own results; results are an output only.

## 3. Data flow

1. A seeded scenario, task set, signal or topology is constructed.
2. The core model advances in discrete steps (ticks or control steps).
3. Metrics are accumulated independently of the decision logic where possible
   (for example, a ground-truth collision checker rather than the agents' beliefs).
4. `experiments/` writes machine-readable results under `results/`.
5. `make_figures.py` and `make_animation.py` read those results or re-run the
   seeded simulator to produce visual artefacts.

## 4. Algorithms / numerical methods

See `README.md` for the high-level description and, where present,
`docs/DESIGN.md` or `DEVELOPMENT_GUIDE.md` for the full derivation. The
implementation is the authoritative reference: start at the module table in
section 2 and follow the entry point used by `PYTHONPATH=src python -m pytest -q tests`.

Reproducibility rules:
- Every stochastic component is driven by an explicit seed.
- Experiment parameters are recorded in the result rows.
- A change to a result number requires regenerating the CSV/JSON, not editing prose.

## 5. Results and evidence

- With no failures, PDR is 0.33 (flood), 0.55 (hop), 0.83 (ETX), 0.82 (energy-aware) — `results/summary.md`.
- First battery death: 406 ticks for flooding vs 3027 (ETX) and 3804 (energy-aware) — `results/summary.md`.
- Energy-aware ETX delays first death by about 777 ticks vs ETX with similar PDR and about 3% more energy per delivered packet — `results/summary.md`.
- Under 30% node failures, refresh every 25 ticks gives PDR 0.81 vs 0.74 at 1000 ticks; neighbouring intervals overlap — `results/summary.md`.

## 6. Animation pipeline

`python experiments/make_animation.py` renders `figures/demo_routing.gif`. It uses the project's own simulator
(or an explicitly documented pure-Python reference of the same controller) and
Matplotlib's Pillow writer. Frames are subsampled to keep the GIF small; the
underlying trajectory is not resampled or smoothed. Recorded energy-aware run: nodes are coloured by residual energy, the current parent tree is drawn, and delivery/death counts advance with simulated time.

## 7. Build, test and CI

```bash
pip install -r requirements.txt
PYTHONPATH=src python -m pytest -q tests
python experiments/run_experiments.py && python experiments/summarize.py && python experiments/make_figures.py
python experiments/make_animation.py
```

CI (`.github/workflows/ci.yml`) runs on push and pull request. Jobs install the
documented dependencies, set `PYTHONPATH=src` where required, and run the test
suite. Repositories that call C code install a system compiler in CI; footprint
measurement with cross-compilers is deliberately optional.

## 8. Extension points

- Add a new scenario/policy by extending the corresponding factory or registry
  and a seeded test, then re-run the full experiment suite.
- Add a new metric by writing it into the result row and updating
  `experiments/summarize.py` and the README table together.
- Add a new animation by recording the relevant simulator state (prefer an
  optional `record` flag over duplicating the stepping logic) and saving via
  `FuncAnimation`/`PillowWriter` in `experiments/`.

## 9. Known limitations

- No MAC contention, collisions, queueing or duty-cycled latency.
- Abstract energy units, symmetric static links and uniform random topology.
- Battery size was tuned on separate seeds, so absolute lifetime conclusions depend on it.
- Not a re-implementation of RPL, Thread MLE or Wi-SUN; it isolates the routing-metric question.

## 10. Relation to the rest of the portfolio

Networks counterpart to `iot-energy-lab` and communication model discussion in `stc-corridors`.

## 11. Release metadata

`CITATION.cff` carries title, author (Yusuf Ndanusa Yahaya), version 0.1.0,
release date, repository URL and MIT license. No DOI or ORCID is claimed.
