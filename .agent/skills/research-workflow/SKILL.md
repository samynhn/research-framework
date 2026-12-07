---
name: research-workflow
description: Set up, run, restore, or analyze a research experiment in this framework using project-owned entry points and versioned run records.
---

# Research workflow

Read the [repository rules](../../AGENTS.md), the [experiment layout](../../../experiments/README.md), and the [run manifest contract](../../../results/README.md).

- Find the experiment and any baseline reports in the [research index](../../../docs/index.md). For a new study, record the question, baseline, changed variable, and benchmark controls before running it. Reuse the same experiment for configuration sweeps.
- Resolve the project entry point, source commit, upstream pin, and input revisions. Compare the required upstream SHA to the reference checkout before using it. Resolve any mismatch before proceeding.
- Use the native project environment. Isolate independent project code changes in linked worktrees. For a formal run, commit the code and resolved config first, verify the launch uses that checkout, and assign a unique run directory.
- Save the manifest and small metrics with the run. Record failures and retain the large outputs needed to verify conclusions through DVC or the registered artifact source.
- Link each conclusion to its run IDs and baseline. Keep cross-experiment interpretations and subsequent work in the [research directions](../../../docs/directions.md) and [next steps](../../../docs/next.md).
