<p align="center">
  <img src="assets/repo-logo.svg" alt="sched_brs logo" width="100%">
</p>

# Bounded Responsiveness Scheduler (BRS)

Artifact repository for the paper *"Practical Bounded Responsiveness
Scheduling for Low-Latency Mobile Systems"*, accepted to the
**IEEE Transactions on Mobile Computing (TMC)**, 2026
(manuscript ID: TMC-2026-01-0047).

BRS lets interactive tasks accumulate CFS virtual runtime more slowly, with a
strictly bounded bias (`vruntime_i += Δt · (1 − α · B_i)`, `1 − α·B_i ∈ [0.65, 1.0]`),
an interactivity-aware tie-break, a hybrid (α, β) controller and an aging
guardrail. The artifact is a discrete-event **simulator** of that mechanism with
benchmarks, analysis scripts and tests, plus **illustrative** (not build-ready)
Linux kernel patch sketches.

## Repository layout

📊 **Visual guide:** [docs/README.md](docs/README.md) — BRS evaluation dashboard, mechanism diagram, fairness/energy charts and adversarial-gaming figure.

| Folder    | Description                                                                                     |
| --------- | ----------------------------------------------------------------------------------------------- |
| `paper/`  | Camera-ready paper (`main.pdf`) and its LaTeX source (`main.tex` + section files, IEEEtran).    |
| `code/`   | BRS artifact: simulator, benchmarks, analysis scripts, tests, CI script, kernel patch sketches. |
| `ppt/`    | Presentation slides (Korean) summarizing the BRS design and evaluation.                        |
| `assets/` | Repository logo.                                                                                |

```
code/
├── sched_brs_sim/        # simulator: interactivity.py (B_i), scheduler.py (Eq. 2, tie-break,
│                         #   hybrid controller, aging), workloads.py, metrics.py, telemetry.py
├── benchmarks/           # interactive, gaming, ai_inference, data_analytics, streaming, adversarial
│   └── run_all.sh        #   -> results/*.csv
├── scripts/              # analyze_results.py, doe_sweep.py, log_adaptation.py, gen_synth.py,
│                         #   run_gui_redraw.sh (placeholder)
├── tests/                # simulator bounds and CSV analysis regression tests
├── ci/run_tests.sh       # full pipeline: compile, tests, benchmarks, analysis, DOE, traces, dataset
├── kernel_patches/       # sched_brs.patch (single illustrative diff)
├── kernel_patches_mvp/   # 0000..0008 illustrative patch series + README
└── results/              # generated outputs (git-ignored)
```

## Requirements

- Python 3 with the standard library only (no third-party packages).
- The shell scripts call `python`; if your system only has `python3`, create a
  virtual environment first (`python3 -m venv .venv && source .venv/bin/activate`).
- For the paper: TeX Live with `latexmk`, `pdflatex` and `bibtex`.

## Running the artifact

All commands run from `code/`:

```bash
cd code
export PYTHONPATH="$PWD"
bash benchmarks/run_all.sh                                          # results/*.csv
python scripts/analyze_results.py --input results --out results/summary.json
bash ci/run_tests.sh                                                # full pipeline
```

Individual studies:

```bash
python scripts/doe_sweep.py        # DOE surrogate fits and closed-form (α*, β*)
python benchmarks/adversarial.py   # adversary CPU share vs CFS
python scripts/log_adaptation.py   # controller-adaptation traces -> results/adaptation/
python scripts/gen_synth.py        # synthetic token dataset -> results/synth_tokens.txt
```

The simulator reproduces the mechanism and the trends of the paper, not
real-kernel numbers. See [`code/README.md`](code/README.md) for the mechanism,
data flow and expected output.

## Tests

```bash
cd code
python -m unittest discover -s tests -v
```

## Building the paper

```bash
cd paper
latexmk -pdf main.tex     # produces main.pdf
latexmk -c                # remove build intermediates (keeps main.pdf)
```

See [`paper/README.md`](paper/README.md).

## Citation

See the citation entry (plain text and BibTeX) in [`code/README.md`](code/README.md#citation).

## License

Apache-2.0. See [`code/LICENSE.md`](code/LICENSE.md).
