#!/usr/bin/env python3
"""Verify (or, with --write, record) the pin of the analysis target.

A mismatch is an error, never a warning: an analysis result is only meaningful for the
exact source tree it was produced from.  "--built" additionally checks the build products
the analysis reads (startup script, compile database)."""
import hashlib, json, os, subprocess, sys

def git(root, *a):
    return subprocess.run(["git", "-C", root, *a], check=True, capture_output=True, text=True).stdout.strip()

def observe(root):
    subs = {}
    for line in git(root, "submodule", "status", "--recursive").splitlines():
        parts = line.strip().split()
        subs[parts[1]] = parts[0].lstrip("+-U")
    return {"commit": git(root, "rev-parse", "HEAD"),
            "commit_date": git(root, "log", "-1", "--format=%cI"),
            "dirty": bool(git(root, "status", "--porcelain", "--ignore-submodules=none",
                              "--untracked-files=no")),
            "submodules": subs}

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def main():
    pin_path, root = sys.argv[1], sys.argv[2]
    obs = observe(root)
    if "--write" in sys.argv:
        pin = {"schema": "kairos-target-pin/1",
               "bundle": {"url": "https://github.com/nasa/cFS.git", "commit": obs["commit"],
                          "commit_date": obs["commit_date"], "submodules": obs["submodules"]},
               "build": {"config": "native_std", "make_goals": ["native_std.prep", "native_std.install"],
                         "cmake_args_file": "build-native_std/stamp.prep",
                         "mission_config": "sample (sample_defs/)", "cpu": "cpu1",
                         "startup_script": "build-native_std/exe/cpu1/cf/cfe_es_startup.scr",
                         "compile_database": "build-native_std/native/default_cpu1/compile_commands.json"}}
        if os.path.exists(os.path.join(root, pin["build"]["startup_script"])):
            pin["build"]["startup_script_sha256"] = sha(os.path.join(root, pin["build"]["startup_script"]))
            pin["build"]["cmake_args"] = open(os.path.join(root, pin["build"]["cmake_args_file"])).read().strip()
        json.dump(pin, open(pin_path, "w"), indent=1, sort_keys=True)
        print("pin written:", obs["commit"], len(obs["submodules"]), "submodules")
        return 0
    pin = json.load(open(pin_path))
    bad = []
    if obs["dirty"]:
        bad.append("working tree has local modifications")
    if obs["commit"] != pin["bundle"]["commit"]:
        bad.append("bundle commit %s != pinned %s" % (obs["commit"], pin["bundle"]["commit"]))
    for k, v in pin["bundle"]["submodules"].items():
        if obs["submodules"].get(k) != v:
            bad.append("submodule %s: %s != pinned %s" % (k, obs["submodules"].get(k), v))
    for k in obs["submodules"]:
        if k not in pin["bundle"]["submodules"]:
            bad.append("submodule %s is not in the pin" % k)
    if "--built" in sys.argv:
        b = pin["build"]
        for rel in (b["startup_script"], b["compile_database"]):
            if not os.path.exists(os.path.join(root, rel)):
                bad.append("missing build product " + rel)
        s = os.path.join(root, b["startup_script"])
        if os.path.exists(s) and b.get("startup_script_sha256") and sha(s) != b["startup_script_sha256"]:
            bad.append("startup script differs from the pinned one")
    if bad:
        print("PIN MISMATCH:\n  " + "\n  ".join(bad)); return 1
    print("pin verified:", obs["commit"], len(obs["submodules"]), "submodules",
          "(built)" if "--built" in sys.argv else "")
    return 0

if __name__ == "__main__":
    sys.exit(main())
