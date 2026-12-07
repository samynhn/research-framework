# Research Framework architecture

One root Git repository tracks research code, configuration, reports, and version metadata. Each project keeps its own runner, package layout, and environment. The first end-to-end milestone is to rerun a small study from a clean checkout, restore a previous result, and trace its report to the exact code and input revisions.

## Layout

```text
research-framework/
├── ref/                                # Read-only upstreams, pinned as Git submodules
│   └── <upstream>/
├── dev/                                # Project code edited in Git worktrees
│   └── <project>/
├── experiments/
│   └── EXP-001-example/
│       ├── spec.md                     # Hypothesis, controls, metrics, and comparison conditions
│       ├── configs/
│       ├── run.sh                      # Calls the project's own entry point
│       └── analyze.py
├── results/
│   └── EXP-001-example/
│       ├── report.md                   # Results, limitations, conclusions, and run IDs
│       └── runs/
│           └── <run-id>/
│               ├── manifest.json
│               ├── metrics.json
│               └── outputs.dvc
├── benchmarks/                         # Shared evaluation cases, scoring, and aggregation
├── configs/                            # Shared config and machine-local path examples
├── data/                               # Dataset revisions, splits, and DVC pointers
├── artifacts/                          # Registry of reusable research outputs
├── assets/                             # Small shared media for documentation
├── tests/
│   ├── architecture/
│   ├── smoke/
│   ├── regression/
│   └── fixtures/
├── docs/
│   ├── monorepo-plan.md
│   ├── index.md                        # Entry point for studies and reports
│   ├── directions.md                   # Decisions across studies and open hypotheses
│   └── next.md                         # Prioritized work and completion criteria
├── scripts/
├── AGENTS.md
├── .agent/
│   ├── AGENTS.md
│   └── skills/research-workflow/SKILL.md
├── upstreams.yaml
├── .gitmodules
└── .dvc/
```

- Register upstream paths and URLs in `.gitmodules`. The root Git index stores the exact reference revision. Use `python3 scripts/source_permissions.py lock` to make `ref/` and `dev/` read-only in the primary checkout. Use `unlock` for a deliberate import or source update, then lock them again.
- Record the upstream URL, license, and import SHA for `dev/<project>` in `upstreams.yaml`. Update a reference pin separately from changes to the research copy. Keep older baselines reproducible and run a native smoke test before adopting a new source revision.
- Preserve native launchers, environment definitions, and license notices. Pin and document any nested submodules, Git LFS objects, and extra dependencies that a source archive does not include. Name the native runner in the experiment config when multiple implementations are available.
- Keep shared evaluation cases, input conditions, metrics, and aggregation in `benchmarks/`. Each project owns its internal execution and preprocessing. Report which evaluation protocol each result uses.
- Register datasets and splits in `data/`. Register reusable outputs and derived assets in `artifacts/`. Keep each run's outputs with its result, then link to that run and its artifact reference when using the outputs elsewhere. Put small shared documentation media in `assets/`.
- Link experiments and reports in [the research index](index.md). Record the conclusion for an individual experiment in its report. Use [Research directions](directions.md) for conclusions across studies and [Next steps](next.md) for follow-up work.

## Branches and worktrees

Keep reproducible baselines, verified shared code, and indexes on `main`. Use a branch such as `research/runtime-comparison` and a writable Git worktree when a project change needs an independent checkout. One worktree can serve a single codebase or a coordinated change spanning several projects. Use separate worktrees when changes need to evolve independently, even within the same project.

Use the same source commit for sweeps over input versions, parameter values, or seeds. Give each execution its own run ID and output directory. Start formal or long-running jobs from a clean commit and verify that the runner loads the code from that checkout. Before removing a worktree, make sure the commits cited by its reports are reachable through a retained branch or tag.

Initialize references with `git clone --recurse-submodules` or `git submodule update --init --recursive`. A development worktree can read from the primary checkout once the reference SHA is verified. If the SHA differs, obtain a separate read-only checkout at the recorded revision. An automated, shared cache keyed by upstream repository and full SHA is a possible later addition. Use a controlled mirror if an older upstream revision would otherwise become unavailable.

## Studies, results, and DVC

One experiment answers one research question. Each run is a distinct execution. A sweep across input sizes or random seeds can share one experiment ID when it answers the same question. Give a follow-up intervention its own experiment when it asks a new question, and link its source reports and run IDs.

A formal run manifest records the following. See the [manifest contract](../results/README.md) for the fields enforced by the architecture suite.

| Category | Record |
| --- | --- |
| Source | Full root commit SHA, upstream revision, and checkout state |
| Launch | Experiment and run IDs, exact command, resolved config path, and config hash |
| Inputs | Input and artifact versions, evaluation protocol, and case list |
| Environment | Python or container version, dependency lock, hardware, and random seeds where applicable |
| Outputs | Run status, metrics location, DVC pointer, or external artifact ID |

Track code, configs, manifests, small metrics, reports, and DVC pointers in Git. Use DVC or an approved artifact store for large outputs such as logs, derived datasets, and binary artifacts. For external artifacts or datasets, record the source and revision and reuse a cache when practical. Each worker writes to a separate run directory. Aggregate shared reports after the workers finish and keep records of failures and runs that showed no improvement.

Start with native runners and register the outputs you need after each run. Share a DVC remote across execution hosts and verify restoration with `dvc pull` from a clean checkout. A local remote is sufficient for a trial. Consider a DVC experiment queue once a pipeline can be reproduced independently.

## Architecture tests and CI

Run `python3 -m unittest discover -s tests/architecture -v` from the repository root. The CPU-only suite can inspect Git's index without initializing reference checkouts.

| Check | Contract |
| --- | --- |
| `test_source_boundaries` | Reference Git links match registered submodules under `ref/`. Project source belongs to the root Git repository and has no nested checkout under `dev/`. |
| `test_dependency_direction` | Project code has no static absolute imports from this repository's `experiments` or `results` packages. |
| `test_experiment_layout_and_run_manifests` | Result IDs match experiments. Tracked runs have manifests with the expected version, IDs, full source SHA, and config path and hash format. |
| `test_git_artifact_boundaries` | Large blobs and common binary result formats stay out of Git, with an allowance for small test fixtures. |

As projects are imported, add focused smoke tests for native launch and manifest output. Use a small fixed set of evaluation cases for regressions in scoring, preprocessing, or known project behavior. Run the relevant native smoke test when a runner or project changes. Validate historical checkout, DVC restore, and report regeneration separately from a clean checkout.

## Agent guidance

Start with [AGENTS.md](../AGENTS.md). The [repository rules](../.agent/AGENTS.md) define source ownership and layout. The [research workflow skill](../.agent/skills/research-workflow/SKILL.md) covers experiment setup, execution, and analysis.

## Adoption sequence

1. **Start from the template.** Check the directory layout and run the architecture suite.
2. **Import one complete study.** Bring the native runner, baseline and intervention configs, analysis, and one report. Record missing historical information explicitly in the manifest.
3. **Verify cross-machine recovery.** From a clean checkout, obtain the current reference and one historical reference, restore a DVC output, regenerate one report figure, and run a small native smoke test.
4. **Migrate the remaining studies by priority.** Use the previous workspace as the source until each batch of code and results has been verified.

References: [Git worktree](https://git-scm.com/docs/git-worktree) · [Git submodules](https://git-scm.com/docs/gitsubmodules) · [DVC remote storage](https://doc.dvc.org/user-guide/data-management/remote-storage)
