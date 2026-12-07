# Research workflow

Use the [quick start](../README.md#get-started) to create and clone a research repository. The commands below assume you are at the repository root.

## Set up a checkout

The architecture tests require Git and Python 3.10+. To run a study, add the project code, prepare its environment, and provide the inputs required by the study. Install DVC when you need to store or restore large outputs.

For a checkout cloned without submodules, run `git submodule update --init --recursive` before using the references. The permission helper applies local filesystem permissions to the primary checkout's `ref/` and `dev/`. Run it after cloning. Use `unlock` before an intentional source import or a checkout change that needs to update those files, and `lock` afterward.

When creating a repository from the template, select **Private** if you want to keep the research workspace private. [GitHub template guide](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template).

## Import a project

Keep the original project in `ref/` as a read-only reference. A Git submodule pins its exact upstream commit. Track an editable copy, such as the code released with a paper, in `dev/<project>/` using this repository's Git history. Keep the project's own entry points and environment.

1. Choose an upstream Git URL, project directory name, and full upstream commit SHA. Check the upstream terms before copying or redistributing its files.
2. In the primary checkout, set `project` to the directory name, `upstream_url` to the Git clone URL, and `upstream_sha` to the full commit SHA. Run the following commands. The archive step imports tracked source from the pinned commit.

   ```sh
   python3 scripts/source_permissions.py unlock
   git submodule add "$upstream_url" "ref/$project"
   git -C "ref/$project" checkout --detach "$upstream_sha"
   git -C "ref/$project" submodule update --init --recursive
   mkdir -p "dev/$project"
   git -C "ref/$project" archive "$upstream_sha" | tar -x -C "dev/$project"
   ```

3. Preserve the upstream license, notices, launcher, and environment files. Handle any nested submodule code, Git LFS objects, and runtime dependencies separately and record their versions. The archive command does not materialize nested submodule contents or fetch LFS objects. External datasets and artifacts may have separate licenses and download requirements.
4. Update [`upstreams.yaml`](../upstreams.yaml) with the source URL, upstream license, and the SHA used to import `dev/<project>`. The Git submodule pin tracks the reference separately, so later reference updates can be reviewed independently of changes to the research copy.
5. Stage `.gitmodules`, `upstreams.yaml`, `ref/<project>`, and `dev/<project>`. Run the architecture tests against the staged additions, commit the import, and lock the primary checkout again.

## Define the experiment and isolate code changes

Create a directory such as `experiments/EXP-001-runtime-comparison/` for one research question. Put the hypothesis, baseline, intervention, controls, and metrics in `spec.md`. Keep resolved settings in `configs/` and call the project's own entry point from the experiment launcher. For example, compare two implementations on the same inputs and measure elapsed time. Keep any shared cases, metrics, and scoring rules in `benchmarks/`.

Run config sweeps over inputs, parameter values, or seeds from the same source commit. Give each run a distinct ID and output directory. Use a branch and linked worktree when a change to project code needs an independent writable checkout.

```sh
git worktree add -b research/runtime-comparison ../research-framework-runtime-comparison main
cd ../research-framework-runtime-comparison
```

Use one active worktree per independently developed code change. A worktree can cover one project or a change that spans several projects. Configure machine-specific paths by copying `configs/local-paths.example.yaml` to the Git-ignored `configs/local-paths.yaml`. If an experiment reads a reference from the primary checkout, verify its upstream SHA against the study's pinned version. Obtain a separate read-only checkout at the recorded SHA for a historical reference when the primary pin has moved.

## Record and restore results

1. Commit the code and resolved config before launching a formal run. Record the full SHA with `git rev-parse HEAD` and compute the SHA-256 of the resolved config with `sha256sum <config-path>` on Linux.
2. Create `results/<experiment-id>/runs/<run-id>/manifest.json` with the schema version, matching IDs, source SHA, and repository-relative config path and hash. Also record the exact command, upstream revisions, input versions, seeds where applicable, environment, status, and artifact locations. See the [manifest contract](../results/README.md).
3. Keep small metrics beside the manifest. Put the baseline comparison, conclusions, limitations, and run IDs in `results/<experiment-id>/report.md`. Link the report from the [research index](index.md). Record decisions across experiments and next actions in [research directions](directions.md) and [next steps](next.md).
4. Keep the source commit used for a report reachable from a published branch or tag in your research repository before removing its worktree.

Use DVC for selected large outputs such as derived data, logs, and binary outputs. The template includes the DVC project configuration. Set up a remote before your first use. For a local test, set `dvc_storage_dir` to an existing directory outside the repository, then run:

```sh
dvc remote add --local -d research "$dvc_storage_dir"
run_dir=results/EXP-001-runtime-comparison/runs/run-001
dvc add "$run_dir/outputs"
dvc push "$run_dir/outputs.dvc"
```

Run the example once the runner has produced `outputs/`. Commit the generated `outputs.dvc` and `.gitignore` alongside the manifest. For cross-server research, configure an accessible shared remote and keep credentials in local configuration. Restore by checking out the Git revision containing the run's DVC pointer, configuring access to the same remote, and running `dvc pull path/to/outputs.dvc`. Use the manifest's source SHA to reproduce the original run. [DVC remote storage](https://doc.dvc.org/user-guide/data-management/remote-storage).

## Check repository boundaries

Run the same checks locally that the [architecture workflow](../.github/workflows/architecture.yml) runs on pushes and pull requests. Stage new files before running the tests so Git can include them in the checks.

```sh
python3 -m unittest discover -s tests/architecture -v
```

| Architecture check | What it enforces |
| --- | --- |
| Source boundaries | Gitlinks belong directly under `ref/`. Each pin must match a path registered with a URL in `.gitmodules`. The check also flags tracked files under the former source directories `projects/` and `repo/` and nested Git checkouts under `dev/`. |
| Dependency direction | Python sources in `dev/` cannot use static absolute imports from the monorepo's `experiments` or `results` packages. |
| Experiments and manifests | Experiment IDs follow `EXP-001-short-name` and result directories have matching experiments. Tracked runs require a version-1 manifest with matching IDs, a full Git SHA, and a repository-relative config path and SHA-256. The check validates the hash format. |
| Output storage | Rejects Git blobs larger than 10 MiB, selected binary artifact extensions, and `.npz` files under `results/`. Fixtures up to 1 MiB under `tests/fixtures/` are exempt. |

The architecture suite includes four additional tests for the rule implementations. Add native smoke tests for launcher and manifest integration, and regression tests for fixed evaluation cases as projects are imported. These checks run separately from the current CPU-only architecture suite.

## Publish your own template

Push the scaffold to the GitHub repository you want to distribute, then enable **Settings → General → Template repository**. Review the repository's commit history and author metadata before making it public. Use the public template to create a separate private research repository when your team needs to keep experiments, results, or upstream access private. [GitHub template settings](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository).
