# Research Framework Repository Rules

- Keep one research Git repository. Track editable project code in `dev/` with the root Git index. Preserve each upstream's license, native entry points, and environment. Keep nested repositories out of `dev/`.
- Treat `ref/` as read-only upstream reference code. Only a deliberate, separate upstream update changes a registered gitlink. Resolve historical references by repository and full upstream SHA.
- Keep `dev/` read-only in the primary checkout. Make research edits in writable linked worktrees of this repository. Share a worktree for config sweeps and split worktrees when code changes need independent branches.
- Keep each research question under `experiments/<experiment-id>/`. Record conditions in config and use the project's own runner. Put common case lists and scoring in `benchmarks/`. Project code must not depend on a specific monorepo experiment or its outputs.
- Keep dataset records and pointers in `data/`, reusable research artifacts in `artifacts/`, and shared documentation media in `assets/`. Link promoted artifacts to their producing run.
- Put reports, small metrics, manifests, and DVC pointers under `results/<experiment-id>/`. Each run gets a separate output directory. Save large payloads with DVC or a registered artifact source.
- Record the exact source commit, upstream revision, resolved configuration, and run conditions. Launch formal or long-running jobs from a clean commit. Keep commits referenced in reports reachable from a branch or tag.
- Record individual conclusions in the result report and cross-experiment decisions in `docs/directions.md`. Link evidence and keep next actions in `docs/next.md`.
- Update the architecture checks when directory contracts, upstream registration, or run metadata change. Run `python3 -m unittest discover -s tests/architecture -v`. Run relevant native smoke and regression checks for project or runner changes.
