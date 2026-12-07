"""Verify the research repository's boundaries with Git and the standard library."""

import ast
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENT_ID = re.compile(r"EXP-[0-9]{3,}-[a-z0-9]+(?:-[a-z0-9]+)*")
GIT_SHA = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
SHA256 = re.compile(r"[0-9a-f]{64}")
ARTIFACT_EXTENSIONS = {".ckpt", ".mp4", ".mov", ".webm", ".parquet", ".pth", ".pt", ".safetensors"}
MAX_BLOB_BYTES = 10 * 1024 * 1024


def git(root, *args, input_data=None):
    return subprocess.check_output(["git", *args], cwd=root, input=input_data)


def index_entries(root):
    entries = {}
    for entry in git(root, "ls-files", "--stage", "-z").split(b"\0"):
        if not entry:
            continue
        info, path = entry.split(b"\t", 1)
        mode, sha, stage = info.decode("ascii").split()
        if stage != "0":
            raise ValueError(f"merge conflict in {os.fsdecode(path)}")
        entries[os.fsdecode(path)] = (mode, sha)
    return entries


def submodule_paths(root):
    config = git(root, "config", "--file", ".gitmodules", "--null", "--list")
    modules = {}
    for entry in config.decode().split("\0"):
        key, _, value = entry.partition("\n")
        if key.startswith("submodule.") and key.endswith((".path", ".url")):
            name, field = key.rsplit(".", 1)
            modules.setdefault(name, {})[field] = value

    paths = []
    for name, fields in modules.items():
        if not fields.get("path") or not fields.get("url"):
            raise ValueError(f"{name} must register a path and URL")
        paths.append(fields["path"])
    if len(paths) != len(set(paths)):
        raise ValueError("duplicate submodule paths in .gitmodules")
    return set(paths)


def reference_issues(entries, registered):
    refs = {name for name, (mode, _) in entries.items() if name.startswith("ref/") and mode == "160000"}
    for name in sorted(refs ^ registered):
        yield f"{name} must match a registered ref/ gitlink"
    for name in sorted(registered):
        if not name.startswith("ref/") or len(PurePosixPath(name).parts) != 2:
            yield f"{name} must be an immediate child of ref/"
    for name, (mode, _) in entries.items():
        if name.startswith("ref/") and name != "ref/README.md" and mode != "160000":
            yield f"{name} must be in an upstream submodule"
        if mode == "160000" and not name.startswith("ref/"):
            yield f"{name} is a gitlink outside ref/"


def experiment_ids(entries, folder):
    return {
        parts[1]
        for name in entries
        if (parts := name.split("/"))[0] == folder and len(parts) > 2
    }


def manifest_issues(document, experiment_id, run_id):
    if not isinstance(document, dict):
        yield "manifest must be a JSON object"
        return
    for field, expected in (("experiment_id", experiment_id), ("run_id", run_id)):
        if document.get(field) != expected:
            yield f"{field} must match its directory ({expected})"
    if type(document.get("schema_version")) is not int or document["schema_version"] != 1:
        yield "schema_version must be 1"
    commit = document.get("git_commit")
    if not isinstance(commit, str) or not GIT_SHA.fullmatch(commit):
        yield "git_commit must be a full Git SHA"

    config = document.get("config")
    if not isinstance(config, dict):
        yield "config must include a relative path and SHA-256"
        return
    path, digest = config.get("path"), config.get("sha256")
    if not isinstance(path, str) or not path or PurePosixPath(path).is_absolute() or ".." in PurePosixPath(path).parts:
        yield "config.path must be relative to the repository"
    if not isinstance(digest, str) or not SHA256.fullmatch(digest):
        yield "config.sha256 must contain 64 lowercase hex digits"


def project_imports(source):
    try:
        tree = ast.parse(source)
    except SyntaxError:
        # Vendored projects may use a different interpreter or include syntax fixtures.
        return
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names = [node.module]
        else:
            continue
        for name in names:
            if name.split(".", 1)[0] in {"experiments", "results"}:
                yield f"line {node.lineno}: {name}"


def artifact_issues(root, entries):
    blobs = {name: sha for name, (mode, sha) in entries.items() if mode in {"100644", "100755"}}
    if not blobs:
        return
    object_ids = sorted(set(blobs.values()))
    data = ("\n".join(object_ids) + "\n").encode()
    sizes = dict(
        line.split() for line in git(
            root, "cat-file", "--batch-check=%(objectname) %(objectsize)", input_data=data
        ).decode().splitlines()
    )
    for name, sha in blobs.items():
        size = int(sizes[sha])
        if name.startswith("tests/fixtures/") and size <= 1024 * 1024:
            continue
        suffix = PurePosixPath(name).suffix.lower()
        if (
            size > MAX_BLOB_BYTES
            or suffix in ARTIFACT_EXTENSIONS
            or (name.startswith("results/") and suffix == ".npz")
        ):
            yield f"{name} ({size} bytes) belongs in DVC or a registered artifact store"


class RepositoryArchitectureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = index_entries(ROOT)

    def assert_no_issues(self, issues):
        self.assertEqual([], list(issues))

    def test_source_boundaries(self):
        self.assert_no_issues(reference_issues(self.entries, submodule_paths(ROOT)))
        self.assert_no_issues(
            f"{name} belongs under dev/"
            for name in self.entries
            if name.split("/", 1)[0] in {"projects", "repo"}
        )
        nested = []
        for parent, dirs, files in os.walk(ROOT / "dev"):
            if ".git" in dirs or ".git" in files:
                nested.append(str(Path(parent).relative_to(ROOT)))
                if ".git" in dirs:
                    dirs.remove(".git")
            dirs[:] = [name for name in dirs if name not in {".venv", "__pycache__"}]
        self.assert_no_issues(f"{path} contains a nested Git repository" for path in nested)

    def test_dependency_direction(self):
        violations = []
        for name, (mode, _) in self.entries.items():
            if name.startswith("dev/") and name.endswith(".py") and mode in {"100644", "100755"}:
                source = (ROOT / name).read_bytes()
                violations.extend(f"{name}: {issue}" for issue in project_imports(source))
        self.assert_no_issues(violations)

    def test_experiment_layout_and_run_manifests(self):
        experiments = experiment_ids(self.entries, "experiments")
        results = experiment_ids(self.entries, "results")
        self.assert_no_issues(
            name for name in sorted(experiments | results) if not EXPERIMENT_ID.fullmatch(name)
        )
        self.assert_no_issues(sorted(results - experiments))
        run_paths = set()
        for name in self.entries:
            parts = PurePosixPath(name).parts
            if len(parts) >= 5 and parts[0] == "results" and parts[2] == "runs":
                run_paths.add(parts[:4])
        for parts in sorted(run_paths):
            path = PurePosixPath(*parts, "manifest.json")
            with self.subTest(manifest=path.as_posix()):
                self.assertIn(path.as_posix(), self.entries)
                document = json.loads((ROOT / path).read_text())
                self.assert_no_issues(manifest_issues(document, parts[1], parts[3]))

    def test_git_artifact_boundaries(self):
        self.assert_no_issues(artifact_issues(ROOT, self.entries))


class RuleExamples(unittest.TestCase):
    def test_reference_rule_accepts_a_pin_and_rejects_a_gitlink_in_dev(self):
        entries = {"ref/example-project": ("160000", "a" * 40), "ref/README.md": ("100644", "b" * 40)}
        self.assertEqual([], list(reference_issues(entries, {"ref/example-project"})))
        entries["dev/example-project"] = ("160000", "a" * 40)
        self.assertIn("dev/example-project is a gitlink outside ref/", list(reference_issues(entries, {"ref/example-project"})))

    def test_dependency_rule_allows_native_package_and_catches_research_import(self):
        source = "from example_project.experiments import run_case\nfrom results.analysis import score\n"
        self.assertEqual(["line 2: results.analysis"], list(project_imports(source)))

    def test_manifest_rule_catches_stale_and_unversioned_metadata(self):
        document = {
            "schema_version": 1,
            "experiment_id": "EXP-001-runtime-comparison",
            "run_id": "run-002",
            "git_commit": "a" * 40,
            "config": {"path": "experiments/EXP-001-runtime-comparison/config.yaml", "sha256": "b" * 64},
        }
        self.assertEqual([], list(manifest_issues(document, "EXP-001-runtime-comparison", "run-002")))
        document.update(run_id="run-001", git_commit="main")
        self.assertEqual(2, len(list(manifest_issues(document, "EXP-001-runtime-comparison", "run-002"))))

    def test_artifact_rule_catches_a_staged_video_but_allows_a_dvc_pointer(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            git(root, "init", "-q")
            (root / "capture.mp4").write_bytes(b"fixture")
            (root / "capture.mp4.dvc").write_text("outs: []\n")
            git(root, "add", "--", "capture.mp4", "capture.mp4.dvc")
            issues = list(artifact_issues(root, index_entries(root)))
            self.assertEqual(1, len(issues))
            self.assertIn("capture.mp4 (", issues[0])
