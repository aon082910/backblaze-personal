#!/usr/bin/env python3
"""Tests for .github/scripts/upstream_watch.py's filing: one issue per title per run,
and an older open issue of the same item closed when a newer one is filed.

Nothing here touches GitHub or the network. gh and the checks are replaced by fakes
that record what the script asked for.

Run:  python3 tests/test-upstream-watch.py
"""
import importlib.util, json, os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
FAIL = []
COUNT = [0]


def ok(cond, msg):
    COUNT[0] += 1
    print("%s  %s" % ("ok  " if cond else "FAIL", msg))
    if not cond:
        FAIL.append(msg)


def load():
    spec = importlib.util.spec_from_file_location(
        "upstream_watch", os.path.join(ROOT, ".github", "scripts", "upstream_watch.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.DRY = False
    return m


class FakeGH:
    """Enough of gh for the script: issue list (search or label), create, close."""

    def __init__(self, issues):
        self.issues = {n: dict(number=n, title=t, state=s) for n, t, s in issues}
        self.closed = []

    def __call__(self, *args, check=True):
        a = list(args)
        if a[:2] == ["issue", "list"]:
            state = a[a.index("--state") + 1]
            rows = [i for i in self.issues.values() if state == "all" or i["state"] == state]
            return json.dumps([{"number": i["number"], "title": i["title"]} for i in rows])
        if a[:2] == ["issue", "create"]:
            n = max(self.issues, default=0) + 1
            self.issues[n] = dict(number=n, title=a[a.index("--title") + 1], state="open")
            return "https://github.com/x/y/issues/%d\n" % n
        if a[:2] == ["issue", "close"]:
            n = int(a[2])
            self.issues[n]["state"] = "closed"
            self.closed.append((n, a[a.index("--comment") + 1]))
            return ""
        return ""


def run(m, gh, findings):
    m.gh = gh
    m.notify = lambda *a, **k: None
    m.CHECKS = (("fake", lambda: findings),)
    m.main()


# A newer Wine closes the older open Wine issue, and leaves the others alone.
m = load()
gh = FakeGH([(5, "[update] Wine wine-11.22", "open"),
             (3, "[update] Backblaze client 10.0.4.1081", "open"),
             (7, "[update] Upstream 30b0c37", "open"),
             (2, "[update] Wine wine-11.20", "closed")])
run(m, gh, [("Wine wine-11.23", "Wine wine-", "d", "a")])
new = [n for n, i in gh.issues.items() if i["title"] == "[update] Wine wine-11.23"]
ok(len(new) == 1, "the new Wine is filed once")
ok([n for n, _ in gh.closed] == [5], "only the older open Wine issue is closed")
ok("#%d" % new[0] in gh.closed[0][1], "the closing comment names the newer issue")
ok(gh.issues[3]["state"] == "open" and gh.issues[7]["state"] == "open", "other items stay open")

# Two findings with one title in one run file one issue (ubuntu26 and beta share a base).
m = load()
gh = FakeGH([(10, "[update] jlesage base ubuntu-26.04-v4.15.0", "open"),
             (11, "[update] jlesage base ubuntu-24.04-v4.15.0", "open")])
f = ("jlesage base ubuntu-26.04-v4.15.1", "jlesage base ubuntu-26.04-v", "d", "a")
run(m, gh, [f, f])
titles = [i["title"] for i in gh.issues.values()]
ok(titles.count("[update] jlesage base ubuntu-26.04-v4.15.1") == 1, "a repeated title is filed once")
ok([n for n, _ in gh.closed] == [10], "the older 26.04 base is closed, the 24.04 one is not")

# A finding already filed (and closed) still supersedes an older open issue.
m = load()
gh = FakeGH([(4, "[update] Wine wine-11.21", "open"), (6, "[update] Wine wine-11.23", "closed")])
run(m, gh, [("Wine wine-11.23", "Wine wine-", "d", "a")])
ok(len(gh.issues) == 2, "a known title is not filed again")
ok([n for n, _ in gh.closed] == [4], "the older open one is closed against the known one")

# An older finding never closes a newer open issue.
m = load()
gh = FakeGH([(8, "[update] Wine wine-11.24", "open")])
run(m, gh, [("Wine wine-11.23", "Wine wine-", "d", "a")])
ok(not gh.closed, "a newer open issue is left alone")

# Upstream commits have no order: any other open upstream issue is superseded.
m = load()
gh = FakeGH([(7, "[update] Upstream 30b0c37", "open")])
run(m, gh, [("Upstream abc1234", "Upstream ", "d", "a")])
ok([n for n, _ in gh.closed] == [7], "an older upstream head is closed")

# "Wine wine-" does not reach "WineHQ stable ...".
m = load()
ok(not m.older("Wine wine-", "WineHQ stable 11.0.1", "Wine wine-11.23"), "series prefixes do not overlap")

# check_base groups Dockerfiles that pin the same base into one finding.
m = load()
files = {"Dockerfile.ubuntu24": "FROM jlesage/baseimage-gui:ubuntu-24.04-v4.14.0@sha256:x",
         "Dockerfile.ubuntu26": "FROM jlesage/baseimage-gui:ubuntu-26.04-v4.14.0@sha256:x",
         "Dockerfile.beta": "FROM jlesage/baseimage-gui:ubuntu-26.04-v4.14.0@sha256:x"}
m.os.path.exists = lambda p: p in files
m.read = lambda p: files[p]
m.get_json = lambda url: {"results": [{"name": "%s-v4.15.1" % f} for f in ("ubuntu-24.04", "ubuntu-26.04")]}
out = m.check_base()
keys = sorted(k for k, *_ in out)
ok(keys == ["jlesage base ubuntu-24.04-v4.15.1", "jlesage base ubuntu-26.04-v4.15.1"], "one finding per base tag")
b26 = [f for f in out if f[0].endswith("26.04-v4.15.1")][0]
ok("Dockerfile.ubuntu26" in b26[3] and "Dockerfile.beta" in b26[3], "the 26.04 finding names both Dockerfiles")

print("\n%d checks, %d failed" % (COUNT[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
