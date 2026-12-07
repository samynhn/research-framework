<div align="center">

<p align="center"><img src="assets/monorepo-icon.svg" width="54" height="54" alt="" /></p>

<h1 align="center">Research Framework</h1>

<p align="center">
  A GitHub template for organizing research projects, running experiments, and tracking results.
</p>

<p align="center">
  <a href="#get-started">Get started</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="docs/workflow.md">Workflow guide</a> ·
  <a href="https://github.com/samynhn/research-framework">GitHub</a>
</p>

<p align="center">
  <img src="assets/research-architecture.svg" width="960" alt="Read-only original projects in ref are copied to editable projects in dev. Experiments use shared inputs and produce versioned results. DVC stores large outputs." />
</p>

</div>

## Repository layout

```text
research-framework/
├── ref/            # Original projects as read-only references
├── dev/            # Project code edited in Git worktrees
├── experiments/    # Study specs, configs, and launchers
├── results/        # Reports, run manifests, and DVC pointers
├── benchmarks/     # Shared evaluation cases and scoring
├── configs/        # Shared settings and local path examples
├── data/           # Dataset revisions and splits
├── artifacts/      # Reusable research outputs and assets
├── assets/         # Documentation media
├── tests/          # Architecture, smoke, and regression tests
├── docs/           # Research index, directions, and next steps
├── scripts/        # Repository utilities
├── .agent/         # Agent rules and research skill
├── AGENTS.md       # Entry point for agent guidance
└── upstreams.yaml  # Source, license, and import revision
```

See the [architecture plan](docs/monorepo-plan.md) for the full directory contract. Each native project keeps its own package layout, including its own `src/` where applicable.

## Get started

On the [`samynhn/research-framework` template](https://github.com/samynhn/research-framework), choose **Use this template → Create a new repository**. Set `research_repo_url` to the new repository's clone URL. The architecture checks require Git and Python 3.10+.

```sh
git clone --recurse-submodules "$research_repo_url" research-framework
cd research-framework
python3 -m unittest discover -s tests/architecture -v
python3 scripts/source_permissions.py lock
```

## How it works

1. **Pin the original.** Keep each upstream project at a fixed commit in `ref/` as a read-only reference.
2. **Develop in a worktree.** Track research copies in `dev/` and use Git worktrees to isolate code changes.
3. **Run a study.** Define the research question and run settings in `experiments/`. Use each project's own entry point.
4. **Record the evidence.** Keep reports, metrics, and run manifests in `results/`. Store large outputs in DVC.

The [workflow guide](docs/workflow.md) covers project imports, worktree setup, DVC, and how to reproduce a run.

## Credits and license

Research architecture created by [samynhn](https://github.com/samynhn). Cite this template using the [citation metadata](CITATION.cff).

The original template code and documentation are available under the [MIT License](LICENSE). Imported upstream code, datasets, and artifacts retain their respective terms.
