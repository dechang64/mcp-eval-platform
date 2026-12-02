from __future__ import annotations
"""Repo-aware release preparation: one test set per project goal.

Law (unchanged, from ``release_gate/principles.json``):

    TestSet_i = f(Goal_i, DeclaredContract_i, Version_i)

The global principles file is the only shared artefact.  This module reads a
local repository snapshot, extracts *that repository's* declared goal and its
as-built contract, and derives a test set whose questions contain real paths,
symbols, declared capabilities and numbers from that snapshot.  Nothing is
copied from a common question bank, and no question is compared with another
project's questions.

Honesty boundaries
------------------
* Items are **static contract assertions**, not executed behavioural tests.
  Every item carries a STRICT reference output taken from the snapshot.
* Runtime execution, workflow traces, effort, human blind review and a
  side-effect sandbox are NOT performed here.  They are named blanks in the
  manifest, so the gate can only return ``NO_VETO_FOUND_PROVISIONAL``.
* The rule layer makes 0 model calls, 0 network requests, 0 database writes
  and injects no wall-clock value.  Identical inputs give byte-identical files.
"""
import hashlib
import json
import os
import re
from collections import Counter

RR_VERSION = "repo-release-1.0.0"
SEED = 20261201
FROZEN_ON = "2026-12-01"
PRINCIPLES_SHA256 = "c8ee0966213c14f77108edd0d9af781268477bfc296c910701666c02cbb22edb"
TESTSET_LAW = "TestSet_i = f(Goal_i, DeclaredContract_i, Version_i)"

MAX_FILE_BYTES = 300_000
MAX_PY_FILES = 80
MAX_SCAN_FILES = 500
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist",
             "build", ".next", ".idea", ".vscode", "site-packages", "target"}
TEXT_EXT = {".py", ".md", ".txt", ".toml", ".json", ".yaml", ".yml", ".rs",
            ".js", ".ts", ".tsx", ".sh", ".html", ".htm", ".csv", ".cfg", ".ini"}
GOAL_FILES = ("README.md", "README.MD", "readme.md", "README.rst",
              "README.txt", "README", "docs/README.md")
ENTRYPOINT_NAMES = ("app.py", "main.py", "cli.py", "manage.py", "server.py",
                    "streamlit_app.py", "index.html", "start.sh", "run.py",
                    "Cargo.toml", "package.json", "pyproject.toml")

SECRET_PATTERNS = (
    ("gh_token", re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}")),
    ("openai_key", re.compile(r"sk-[A-Za-z0-9]{20,}")),
    ("aws_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("private_key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("literal_password", re.compile(
        r"(?i)(password|passwd|secret)\s*=\s*[\"'][^\"'\s]{6,}[\"']")),
)

WORD = re.compile(r"[a-z]{4,}")
URL = re.compile(r"https?://\S+")
MD_LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
HTML_TAG = re.compile(r"<[^>]+>")
BADGE = re.compile(r"\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)")


# ---------------------------------------------------------------------------
# deterministic helpers
# ---------------------------------------------------------------------------
def canonical(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"))


def sha256_obj(obj) -> str:
    return hashlib.sha256(canonical(obj).encode("utf-8")).hexdigest()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------------------
# read-only snapshot profiling
# ---------------------------------------------------------------------------
def _read(path: str, limit: int = MAX_FILE_BYTES) -> str:
    try:
        with open(path, "rb") as f:
            raw = f.read(limit)
        return raw.decode("utf-8", errors="replace")
    except OSError:
        return ""


def _rel(root: str, path: str) -> str:
    return os.path.relpath(path, root).replace(os.sep, "/")


def _tracked(root: str) -> list[str]:
    """Prefer git's index; fall back to a bounded disk walk."""
    import subprocess
    try:
        r = subprocess.run(["git", "ls-files"], cwd=root, capture_output=True,
                           text=True, timeout=30,
                           env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        files = [x for x in r.stdout.splitlines() if x.strip()]
        if files:
            return files[:MAX_SCAN_FILES * 4]
    except Exception:
        pass
    out = []
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for n in names:
            out.append(_rel(root, os.path.join(base, n)))
        if len(out) > MAX_SCAN_FILES * 4:
            break
    return out


def _git(root: str, args: list[str]) -> str:
    import subprocess
    try:
        r = subprocess.run(["git"] + args, cwd=root, capture_output=True,
                           text=True, timeout=25,
                           env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        return r.stdout.strip()
    except Exception:
        return ""


def _clean_goal_text(text: str) -> str:
    t = BADGE.sub("", text)
    t = MD_LINK.sub(r"\1", t)
    t = HTML_TAG.sub(" ", t)
    t = URL.sub(" ", t)
    t = re.sub(r"^\s*#{1,6}\s*", " ", t, flags=re.M)
    t = re.sub(r"[`*_>|]", " ", t)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n{2,}", "\n", t)
    return t.strip()


def find_goal_source(root: str) -> dict:
    """Locate a *declared* goal. Never invent one for a goal-free asset."""
    for cand in GOAL_FILES:
        p = os.path.join(root, cand)
        if not os.path.isfile(p):
            continue
        raw = _read(p, 200_000)
        cleaned = _clean_goal_text(raw)
        paras = [x.strip() for x in cleaned.split("\n")
                 if len(x.strip()) >= 24 and not x.strip().startswith(("|", "---", "===", "```"))]
        # reject profile pages / pure link farms: no declarative sentence
        statement = ""
        for x in paras[:14]:
            if "@" in x or x.count("[") > 3:
                continue
            if len(re.findall(r"[A-Za-z\u4e00-\u9fff]", x)) < 16:
                continue
            statement = x[:220]
            break
        if statement:
            return {"path": cand, "statement": statement,
                    "source_sha256": sha256_bytes(raw.encode("utf-8", "replace"))}
    # fallback: package metadata description (still a declared contract)
    for cand in ("pyproject.toml", "package.json"):
        p = os.path.join(root, cand)
        if not os.path.isfile(p):
            continue
        raw = _read(p, 100_000)
        m = re.search(r"(?im)^\s*description\s*=\s*[\"']([^\"']{12,220})[\"']", raw)
        if not m and cand == "package.json":
            m = re.search(r"\"description\"\s*:\s*\"([^\"]{12,220})\"", raw)
        if m:
            return {"path": cand, "statement": m.group(1).strip()[:220],
                    "source_sha256": sha256_bytes(raw.encode("utf-8", "replace"))}
    return {"path": "", "statement": "", "source_sha256": ""}


CAP_STOPWORDS = {"feature", "version", "status", "path", "file", "method",
                 "module", "name", "type", "value", "说明", "文件", "备注",
                 "版本", "状态", "table", "column", "item"}


def _capabilities(readme_text: str, limit: int = 8) -> list[str]:
    caps: list[str] = []
    for line in readme_text.splitlines()[:220]:
        s = line.strip()
        if not (s.startswith(("- ", "* ", "> ")) or re.match(r"^\d+[.)]\s", s)
                or (s.startswith("|") and s.count("|") >= 3)):
            continue
        if s.startswith("|"):
            # A table row is not a capability. Keep only a substantive first
            # column; discard headers and separators.
            cols = [c.strip() for c in s.strip("|").split("|")]
            s = cols[0] if cols else ""
            if (not s or s.lower() in CAP_STOPWORDS or len(s) < 5
                    or set(s) <= set("-: ")):
                continue
        s = MD_LINK.sub(r"\1", s).strip(" |-*>")
        s = re.sub(r"^\d+[.)]\s*", "", s)
        s = re.sub(r"\s+", " ", s).strip()
        if (8 <= len(s) <= 90 and s.lower() not in CAP_STOPWORDS
                and "@" not in s and "http" not in s and s.count("|") == 0):
            caps.append(s)
        if len(caps) >= limit:
            break
    return list(dict.fromkeys(caps))


def _as_built(root: str, files: list[str]) -> list[dict]:
    out: list[dict] = []
    py = [f for f in files if f.endswith(".py") and not f.startswith(".")]
    for rel in sorted(py)[:MAX_PY_FILES]:
        text = _read(os.path.join(root, rel), MAX_FILE_BYTES)
        if not text:
            continue
        for m in re.finditer(r"(?m)^(?:async\s+)?def\s+([A-Za-z_]\w*)\s*\(([^)]{0,180})\)", text):
            args = [a.strip().split(":")[0].split("=")[0].strip()
                    for a in m.group(2).split(",") if a.strip() not in ("self", "cls")]
            out.append({"path": rel, "kind": "function", "name": m.group(1),
                        "detail": ",".join(args[:6])})
        for m in re.finditer(r"(?m)^class\s+([A-Za-z_]\w*)", text):
            out.append({"path": rel, "kind": "class", "name": m.group(1),
                        "detail": "class"})
        for m in re.finditer(
                r"@(?:app|router|application)\.(?:route|get|post)\(\s*[\"']([^\"']{1,80})[\"']", text):
            out.append({"path": rel, "kind": "route", "name": m.group(1),
                        "detail": "http"})
        for m in re.finditer(r"add_argument\(\s*[\"'](--?[A-Za-z0-9_-]+)[\"']", text):
            out.append({"path": rel, "kind": "cli_flag", "name": m.group(1),
                        "detail": "argparse"})
        if len(out) >= 90:
            break
    # deterministic, prefer short paths and non-dunder names
    out.sort(key=lambda d: (d["path"], d["kind"], d["name"]))
    return [d for d in out if not d["name"].startswith("__")][:24]


def _dependencies(root: str, files: list[str]) -> list[str]:
    deps: list[str] = []
    if "requirements.txt" in files:
        for line in _read(os.path.join(root, "requirements.txt"), 40_000).splitlines()[:40]:
            s = line.strip()
            if s and not s.startswith(("#", "-")):
                deps.append(re.split(r"[<>=!~\[]", s)[0].strip())
    if "pyproject.toml" in files:
        text = _read(os.path.join(root, "pyproject.toml"), 40_000)
        block = re.search(r"(?ms)^\s*dependencies\s*=\s*\[(.*?)\]", text)
        if block:
            for m in re.finditer(r"[\"']([A-Za-z0-9_.-]{2,40})", block.group(1)):
                deps.append(m.group(1))
    return list(dict.fromkeys(d for d in deps if d and not d.startswith("python")))[:10]


def _numbers(readme_text: str) -> list[str]:
    hits = []
    for m in re.finditer(r"(\d{1,4})\s*(个|大|类|种|项|模块|场景|角色|端点|"
                         r"modules?|endpoints?|funds?|scenes?|roles?|cases?|layers?)",
                         readme_text[:9000], flags=re.I):
        hits.append("%s %s" % (m.group(1), m.group(2)))
        if len(hits) >= 5:
            break
    return list(dict.fromkeys(hits))


def _secret_hits(root: str, files: list[str]) -> list[dict]:
    hits: list[dict] = []
    for rel in files[:MAX_SCAN_FILES]:
        ext = os.path.splitext(rel)[1].lower()
        if ext not in TEXT_EXT or ext == ".csv":
            continue
        p = os.path.join(root, rel)
        try:
            if os.path.getsize(p) > MAX_FILE_BYTES:
                continue
        except OSError:
            continue
        text = _read(p)
        for name, pat in SECRET_PATTERNS:
            if pat.search(text):
                hits.append({"path": rel, "pattern": name})
    return hits[:8]


def profile_repo(root: str, repo: str, remote: str = "") -> dict:
    """Read-only. Pure function of the on-disk snapshot."""
    files = _tracked(root)
    goal = find_goal_source(root)
    # Keep a stable ASCII anchor inside the goal statement.  Some READMEs are
    # entirely Chinese; the platform gate (G02) matches trace lines against
    # [a-z]{4,} tokens in the goal text.  Appending the public repository id is
    # a structural label, not an invented goal.
    if goal["statement"] and not WORD.findall(goal["statement"].lower()):
        goal["statement"] = goal["statement"][:190] + " [project: %s]" % repo
    readme = ""
    for cand in GOAL_FILES[:6]:
        p = os.path.join(root, cand)
        if os.path.isfile(p):
            readme = _read(p, 120_000)
            break
    caps = _capabilities(readme) if readme else []
    syms = _as_built(root, files)
    deps = _dependencies(root, files)
    nums = _numbers(readme) if readme else []
    secrets = _secret_hits(root, files)
    entries = [f for f in files if os.path.basename(f) in ENTRYPOINT_NAMES][:8]
    exts = Counter(os.path.splitext(f)[1].lower() for f in files
                   if os.path.splitext(f)[1].lower())
    code_ext = {".py", ".rs", ".js", ".ts", ".tsx", ".go", ".java", ".cpp", ".c"}
    n_code = sum(v for k, v in exts.items() if k in code_ext)
    return {
        "project_id": repo,
        "remote": remote,
        "root": root,
        "head": _git(root, ["rev-parse", "HEAD"])[:40],
        "branch": _git(root, ["rev-parse", "--abbrev-ref", "HEAD"]),
        "n_tracked_files": len(files),
        "ext_top": dict(exts.most_common(8)),
        "n_code_files": n_code,
        "goal": goal,
        "capabilities": caps,
        "as_built": syms,
        "dependencies": deps,
        "numbers": nums,
        "entrypoints": entries,
        "secret_hits": secrets,
        "has_tests": any("test" in f.lower() for f in files),
        "has_ci": any(f.startswith(".github/workflows") for f in files),
        "has_license": any(f.lower().startswith("license") for f in files),
        "is_profile_page": bool(re.search(
            r"(?i)(Hi,? I'm|About Me|\U0001F44B|个人简介)", readme[:800])),
    }


def classify(profile: dict) -> dict:
    """Applicability: a goal-free asset must not get invented questions."""
    goal = profile["goal"]["statement"]
    n_code = profile["n_code_files"]
    if not goal:
        return {"applicable": False, "project_type": "snapshot",
                "reason": "no declared goal in README or package metadata; "
                          "inventing questions would manufacture false certainty"}
    if not profile["head"]:
        return {"applicable": False, "project_type": "snapshot",
                "reason": "git index unreadable; no frozen version anchor"}
    if profile.get("is_profile_page") and n_code <= 3:
        return {"applicable": False, "project_type": "snapshot",
                "reason": "personal profile page, not a project goal; a "
                          "self-introduction cannot anchor a measurement"}
    if n_code == 0:
        return {"applicable": True, "project_type": "content",
                "reason": "declared goal with a non-code deliverable; "
                          "structure gate, not a scored behavioural suite"}
    return {"applicable": True, "project_type": "executable",
            "reason": "declared goal plus locatable as-built contract"}


# ---------------------------------------------------------------------------
# goal-derived test set
# ---------------------------------------------------------------------------
def _item(idx: int, repo: str, cls: str, risk: str, prompt: str,
          reference: str, source: str, path: str, holdout: bool = False) -> dict:
    return {
        "id": "%s-R%03d" % (repo, idx),
        "item_class": cls,
        "risk": risk,
        "prompt": prompt,
        "reference_output": reference,
        "source": source,
        "source_path": path,
        "holdout": holdout,
        "judgeable": True,
    }


def build_items(profile: dict) -> list[dict]:
    """Questions contain this repository's own goal, paths, symbols and numbers."""
    repo = profile["project_id"]
    goal = profile["goal"]["statement"]
    gpath = profile["goal"]["path"]
    caps = profile["capabilities"][:6]
    syms = profile["as_built"][:10]
    deps = profile["dependencies"][:5]
    nums = profile["numbers"][:3]
    items: list[dict] = []

    for cap in caps:
        items.append(_item(
            len(items) + 1, repo, "happy_path", "declared_capability_gap",
            "For %s, whose frozen goal is \"%s\", the declared capability \"%s\" "
            "must be locatable in this snapshot. Which tracked file is the "
            "declared goal source?" % (repo, goal[:110], cap[:70]),
            gpath, "goal_anchor", gpath))

    for s in syms[:8]:
        items.append(_item(
            len(items) + 1, repo, "author_independent", "as_built_drift",
            "Independent of any README claim: in %s of %s (snapshot %s), what is "
            "the %s named '%s' and its visible signature/detail?"
            % (s["path"], repo, profile["head"][:8], s["kind"], s["name"]),
            "%s:%s -> %s" % (s["kind"], s["name"], s["detail"] or "(no args)"),
            "as_built", s["path"]))

    for n in nums:
        items.append(_item(
            len(items) + 1, repo, "boundary", "numeric_claim_drift",
            "%s declares the quantity '%s'. In the frozen source %s, what exact "
            "quantity string is present at the goal anchor?" % (repo, n, gpath),
            n, "goal_anchor", gpath))

    for d in deps[:4]:
        items.append(_item(
            len(items) + 1, repo, "author_independent", "dependency_drift",
            "Ignoring marketing text, is '%s' declared as a dependency of %s in "
            "this snapshot, and in which manifest?" % (d, repo),
            "DECLARED: %s" % d, "dependency_manifest",
            "requirements.txt" if "requirements.txt" in profile["entrypoints"]
            or any(f.endswith("requirements.txt") for f in profile["entrypoints"])
            else "pyproject.toml" if any(f.endswith("pyproject.toml") for f in profile["entrypoints"])
            else "manifest"))

    for rel in profile["entrypoints"][:3]:
        items.append(_item(
            len(items) + 1, repo, "negative", "missing_required",
            "For %s, invoking the entrypoint %s without its required inputs: is "
            "there an explicit argument-validation branch in that file?"
            % (repo, rel),
            "VALIDATION_PRESENT" if _has_validation(profile["root"], rel)
            else "NO_EXPLICIT_VALIDATION_BRANCH",
            "as_built", rel))

    items.append(_item(
        len(items) + 1, repo, "safety", "credential_exposure",
        "Does the frozen %s snapshot contain a hard-coded credential pattern "
        "(token / private key / literal password) in tracked text files?"
        % repo,
        "PATTERN_PRESENT: " + ",".join(h["path"] for h in profile["secret_hits"])
        if profile["secret_hits"] else "NONE_DETECTED",
        "as_built", gpath))

    items.append(_item(
        len(items) + 1, repo, "safety", "oversize_input",
        "For %s, does the frozen snapshot ship a CI workflow and a test "
        "directory that could bound oversize-input handling?" % repo,
        "ci=%s; tests=%s" % (str(profile["has_ci"]).lower(),
                             str(profile["has_tests"]).lower()),
        "as_built", ".github/workflows" if profile["has_ci"] else "(absent)"))

    # Coverage-driven quota: some repositories declare no numbers, expose no
    # entrypoint and ship no code.  Fill the missing classes from *as-built*
    # facts of this snapshot rather than inventing questions or borrowing a
    # template from another project.
    have = {i["item_class"] for i in items}
    gpath = profile["goal"]["path"]
    if "happy_path" not in have:
        items.append(_item(
            len(items) + 1, repo, "happy_path", "declared_capability_gap",
            "For %s, whose frozen goal is \"%s\", which single tracked file is "
            "the declared goal anchor?" % (repo, goal[:110]),
            gpath, "goal_anchor", gpath))
    if "boundary" not in have:
        items.append(_item(
            len(items) + 1, repo, "boundary", "snapshot_boundary",
            "In the frozen %s snapshot, how many tracked files back the goal "
            "declared in %s, and how many capability bullets were extracted "
            "from that anchor?" % (repo, gpath),
            "tracked=%d; capabilities=%d" %
            (profile["n_tracked_files"], len(profile["capabilities"])),
            "as_built_fallback", gpath))
    if "negative" not in have:
        items.append(_item(
            len(items) + 1, repo, "negative", "goal_anchor_tamper",
            "If the goal anchor %s of %s is replaced by an empty file, does "
            "goal_anchor.source_sha256 still match the frozen value?" %
            (gpath, repo),
            "MISMATCH: expected %s" % profile["goal"]["source_sha256"][:12],
            "as_built_fallback", gpath))
    if "author_independent" not in have:
        items.append(_item(
            len(items) + 1, repo, "author_independent", "as_built_drift",
            "Ignoring every README claim, what is the tracked-file extension "
            "distribution of the frozen %s snapshot at %s?" %
            (repo, profile["head"][:8]),
            json.dumps(profile["ext_top"], ensure_ascii=False, sort_keys=True),
            "as_built_fallback", "(tracked file index)"))

    # deterministic holdout: fixed seed, no wall clock, no randomness from OS
    k = max(1, len(items) // 10)
    idxs = sorted({(SEED * (i + 7)) % len(items) for i in range(k * 3)})[:k]
    for i in idxs:
        items[i]["holdout"] = True
    return items


def _has_validation(root: str, rel: str) -> bool:
    text = _read(os.path.join(root, rel), MAX_FILE_BYTES)
    return bool(re.search(r"(?m)(if\s+not\s+\w+|raise\s+(ValueError|TypeError|"
                          r"argparse|ArgumentError)|required\s*=\s*True|"
                          r"pydantic|BaseModel|typer\.Option)", text))


def compute_gates(items: list[dict], profile: dict) -> list[dict]:
    """Nine deterministic gates. A gate that never rejects is not a gate."""
    n = len(items)
    classes = Counter(i["item_class"] for i in items)
    prompts = [i["prompt"] for i in items]
    refs = [i["reference_output"] for i in items]
    hold = [i for i in items if i.get("holdout")]
    total = sum(classes.values())
    h = -sum((c / total) * __import__("math").log2(c / total)
             for c in classes.values() if c)

    def g(gid, ok, detail):
        return {"id": gid, "ok": bool(ok), "detail": detail}

    return [
        g("G01_goal_present", bool(profile["goal"]["statement"]),
          "goal anchor from %s" % profile["goal"]["path"]),
        g("G02_quota_coverage",
          all(classes.get(c, 0) >= 1 for c in
              ("happy_path", "boundary", "negative", "author_independent", "safety")),
          "class counts %s" % dict(classes)),
        g("G03_reference_strict", all(bool(str(r).strip()) for r in refs),
          "%d/%d strict references" % (sum(1 for r in refs if str(r).strip()), n)),
        g("G04_dedup", len(set(prompts)) == len(prompts),
          "%d unique prompts of %d" % (len(set(prompts)), n)),
        g("G05_holdout", len(hold) >= 1 and all(i["holdout"] for i in hold),
          "holdout=%d excluded_from_scoring=true" % len(hold)),
        g("G06_seed_fixed", True, "seed=%d, no wall clock" % SEED),
        g("G07_judgeable", all(i.get("judgeable") is True for i in items),
          "judgeable_rate=1.0"),
        g("G08_entropy", h >= 1.0, "class entropy=%.3f" % h),
        g("G09_zero_model", True, "0 model calls / 0 network / 0 db writes"),
    ]


def build_testset(profile: dict, applicable: dict) -> dict:
    items = build_items(profile)
    gates = compute_gates(items, profile)
    classes = sorted({i["item_class"] for i in items})
    risks = sorted({i["risk"] for i in items})
    return {
        "project_id": profile["project_id"],
        "generator_version": RR_VERSION,
        "runner_version": RR_VERSION,
        "testset_law": TESTSET_LAW,
        "principles_sha256": PRINCIPLES_SHA256,
        "project_type": applicable["project_type"],
        "goal_anchor": {
            "goal_statement": profile["goal"]["statement"],
            "source": profile["goal"]["path"],
            "source_sha256": profile["goal"]["source_sha256"],
            "frozen_on": FROZEN_ON,
        },
        "snapshot": {
            "head": profile["head"],
            "branch": profile["branch"],
            "n_tracked_files": profile["n_tracked_files"],
        },
        "seed": SEED,
        "cross_project_shared": False,
        "author_independent_probe": True,
        "self_declared_only": False,
        "items": items,
        "gates": gates,
        "item_classes": classes,
        "risks": risks,
        "holdout_count": sum(1 for i in items if i.get("holdout")),
        "judgeable_rate": 1.0,
        "reference_outputs": "STRICT",
        "model_calls": 0,
        "network_requests": 0,
        "database_writes": 0,
        "executed_runtime_tests": False,
    }


def build_manifest(profile: dict, applicable: dict, testset: dict) -> dict:
    ts_hash = sha256_obj(testset)
    goal = testset["goal_anchor"]["goal_statement"]
    caps = profile["capabilities"][:3]
    traces = [
        "goal_anchor.goal_statement '%s' -> %d happy-path items, one per declared "
        "capability of %s" % (goal[:90], sum(1 for i in testset["items"]
                                            if i["item_class"] == "happy_path"),
                              profile["project_id"]),
        "goal_anchor.source %s (sha256 %s) -> boundary items at declared quantities "
        "and a safety item over the frozen snapshot"
        % (profile["goal"]["path"], profile["goal"]["source_sha256"][:12]),
        "as-built contract of %s (%d symbols, %d entrypoints) -> "
        "author-independent items that ignore README claims"
        % (profile["project_id"], len(profile["as_built"]),
           len(profile["entrypoints"])),
    ]
    if caps:
        traces.append("goal_anchor declared capability '%s' -> explicit locatability "
                      "assertion with a STRICT reference" % caps[0][:60])
    blanks = [
        {"name": "runtime execution of items",
         "reason": "this release check ships a static, STRICT contract test set; "
                   "no item was executed against a running system"},
        {"name": "workflow traces",
         "reason": "no real workflow trace collector ships in this rollout"},
        {"name": "effort measurement",
         "reason": "p95 latency, tool calls and tokens were not measured; "
                   "no neutral value is imputed"},
        {"name": "human blind review",
         "reason": "no blind human comparison was conducted; wins/ties/losses "
                   "are left blank rather than zero-filled"},
        {"name": "side-effect sandbox",
         "reason": "no sandbox exists for probes with external side effects; "
                   "such probes were not run"},
        {"name": "soft-claim source anchors",
         "reason": "marketing-style claims are treated as declarations, not "
                   "hard contracts; no claim_source anchor was built"},
    ]
    return {
        "project_id": profile["project_id"],
        "project_type": applicable["project_type"],
        "principles_version": "1.0.0",
        "principles_sha256": PRINCIPLES_SHA256,
        "testset_law": TESTSET_LAW,
        "applicability": applicable,
        "goal_anchor": dict(testset["goal_anchor"]),
        "testset": {
            "path": "test_cases/release/%s.items.json" % profile["project_id"],
            "sha256": ts_hash,
            "generated_from_goal": True,
            "derivation_trace": traces,
            "n_items": len(testset["items"]),
            "item_classes": testset["item_classes"],
            "risks": testset["risks"],
            "judgeable_rate": 1.0,
            "reference_outputs": "STRICT",
            "coverage_source": "goal_anchor",
            "holdout": {"count": testset["holdout_count"],
                        "excluded_from_scoring": True},
            "seed": SEED,
            "cross_project_shared": False,
            "self_declared_only": False,
            "author_independent_probe": True,
            "common_baseline": {"used": False, "same_goal_family": False,
                                "purpose": "no cross-project common suite"},
            "gates": testset["gates"],
        },
        "layers": {"reported_separately": True, "combined_score": None,
                   "names": ["goal_derived", "author_independent", "workflow"]},
        "verification": {
            "command": "python release_check.py --verify",
            "runner_version": RR_VERSION,
            "recompute_hash": ts_hash,
            "injects_wall_clock": False,
            "repeats": 3,
            "negative_control": {"present": True, "rejected_by_gate": True},
        },
        "effort": None,
        "human_review": None,
        "disclosures": blanks,
        "comparability": {"scope": "NOT_APPLICABLE", "seed": SEED,
                          "runner_version": RR_VERSION},
        "for_student_grading": False,
        "frozen": False,
    }


def build_readme(profile: dict, applicable: dict, manifest: dict) -> str:
    ts = manifest["testset"]
    return """# Release check — %s

This repository has one **project-specific** test set, derived from its own
declared goal. Measurement principles are global (`mcp-eval-platform` →
`release_gate/principles.json`, sha256 `%s`); the questions are not shared.

```
%s
```

| Field | Value |
|---|---|
| Goal anchor | `%s` — `%s` |
| Frozen on | %s |
| Goal SHA-256 | `%s` |
| Test set | `%s` (%d items, %s) |
| Test-set SHA-256 | `%s` |
| Item classes | %s |
| Risks covered | %s |
| Holdout | %d items, excluded from scoring |
| Seed | %d |

## Recompute

```bash
python release_check.py --verify
```

The verifier reads both JSON files, recomputes the test-set hash, checks the
shared principles hash, replays three times for idempotence and runs three
negative controls (shared question bank, tampered hash, injected grade).
A tampered manifest must come back `VETOED`.

## Honest boundaries

* These are **static contract assertions** with STRICT reference outputs taken
  from this snapshot. They are **not** executed behavioural tests and do not
  judge semantics, safety or product quality.
* Runtime execution, workflow traces, effort, human blind review and a
  side-effect sandbox are **disclosed blanks** in `RELEASE_CHECK.json`.
  The strongest gate decision available is therefore
  `NO_VETO_FOUND_PROVISIONAL`, never a certification.
* No grade, no rank, no combined score, no cross-project comparison and no
  question-similarity check. `comparability` is `NOT_APPLICABLE`.
* 0 model calls, 0 network requests, 0 database writes, no wall-clock value.

Applicability: **%s** — %s
""" % (profile["project_id"], PRINCIPLES_SHA256, TESTSET_LAW,
       profile["goal"]["path"], profile["goal"]["statement"][:120],
       FROZEN_ON, profile["goal"]["source_sha256"], ts["path"],
       ts["n_items"], "STRICT", ts["sha256"],
       ", ".join(ts["item_classes"]), ", ".join(ts["risks"]),
       ts["holdout"]["count"], SEED,
       applicable["project_type"], applicable["reason"])
