# USER-GUIDE — mesh-routing-sim

End-user manual. You do not need to edit code to follow this guide.

## 1. What you can do with it

Packet-level simulator comparing flooding, hop count, ETX and energy-aware trees in a static 50-node mesh.

The research question is: *How do routing metrics trade delivery, energy and network lifetime in a lossy low-power mesh?*

## 2. Install

```bash
git clone https://github.com/olamida/mesh-routing-sim.git
cd mesh-routing-sim
pip install -r requirements.txt
```

Python 3.10+ is assumed. On Windows use `.venv\Scripts\activate` instead of
`source .venv/bin/activate` if you create a virtual environment.

## 3. Watch the animation

Open `figures/demo_routing.gif` directly on GitHub or in any image viewer; GitHub plays
GIFs inline. The animation shows: Recorded energy-aware run: nodes are coloured by residual energy, the current parent tree is drawn, and delivery/death counts advance with simulated time.

To regenerate it from source:

```bash
python experiments/make_animation.py
```

## 4. Verify the installation

```bash
PYTHONPATH=src python -m pytest -q tests
```

A passing run prints a test summary with no failures. If a C compiler is
mentioned as missing, install a system C compiler (gcc on Linux, Xcode command
line tools on macOS, MinGW/MSVC on Windows) and rerun.

## 5. Run the full experiments

```bash
python experiments/run_experiments.py && python experiments/summarize.py && python experiments/make_figures.py
```

Outputs appear in `results/` (CSV/JSON/Markdown tables) and `figures/`
(PNG/GIF). Re-running with the shipped seeds should reproduce the shipped
numbers; small differences can occur with different library versions.

## 6. How to read the outputs

- With no failures, PDR is 0.33 (flood), 0.55 (hop), 0.83 (ETX), 0.82 (energy-aware) — `results/summary.md`.
- First battery death: 406 ticks for flooding vs 3027 (ETX) and 3804 (energy-aware) — `results/summary.md`.
- Energy-aware ETX delays first death by about 777 ticks vs ETX with similar PDR and about 3% more energy per delivered packet — `results/summary.md`.
- Under 30% node failures, refresh every 25 ticks gives PDR 0.81 vs 0.74 at 1000 ticks; neighbouring intervals overlap — `results/summary.md`.

## 7. Known limitations (please read)

- No MAC contention, collisions, queueing or duty-cycled latency.
- Abstract energy units, symmetric static links and uniform random topology.
- Battery size was tuned on separate seeds, so absolute lifetime conclusions depend on it.
- Not a re-implementation of RPL, Thread MLE or Wi-SUN; it isolates the routing-metric question.

## 8. Troubleshooting

| Symptom | Likely cause | Action |
|---|---|---|
| `ModuleNotFoundError` | Running from the wrong directory or missing `PYTHONPATH=src` | Run from the repository root and use the exact command in section 4. |
| Build fails with "gcc not found" | No system C compiler | Install gcc/Xcode CLT/MinGW; the pure-Python reference is only for the animation. |
| Animation script cannot find sibling repo | `stc-corridors` not beside `stc-formal` | Clone both repositories side by side, or install `stc` into the environment. |
| Numbers differ from README | Different seeds or library versions | Use the command in section 5 and compare against `results/` in the repo. |

## 9. Getting help

Open an issue with the exact command, your OS/Python version and the last 20
lines of output. Please do not attach private or employer data.
