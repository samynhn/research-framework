# Results

Each experiment has a matching directory with its report and, when available, `runs/<run-id>/manifest.json`. Run IDs match their enclosing directory name. Store large outputs through DVC or a registered artifact source.

The initial manifest contract is a JSON object with integer `schema_version: 1`, strings `experiment_id` and `run_id`, a full `git_commit`, and a `config` object with a repository-relative `path` and a SHA-256 `sha256`. Also record the exact command, upstream revisions, input versions, environment, benchmark conditions, seeds, status, metrics, and artifact identifiers when available. Legacy records can explicitly mark unavailable metadata.
