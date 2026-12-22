"""Validate the reviewed binary release manifest; discover version hints only."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path


def numeric_version(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d+\.\d+\.\d+", value, flags=re.ASCII):
        raise ValueError("Expected a stable numeric version such as 1.6.6")
    return tuple(map(int, value.split(".")))


def validate(version, sha256, latest, *, stable=False):
    if stable:
        numeric_version(version)
    elif not isinstance(version, str) or not re.fullmatch(
        r"[0-9]+\.[0-9]+\.[0-9]+([.-][A-Za-z0-9._-]+)?", version
    ):
        raise ValueError("Invalid upstream version")
    if len(version) > 128:
        raise ValueError("Version exceeds Docker tag length")
    if not isinstance(sha256, str) or not re.fullmatch(r"[a-fA-F0-9]{64}", sha256):
        raise ValueError("Expected a 64-character binary SHA-256 checksum")
    if not isinstance(latest, bool):
        raise ValueError("set_latest must be a boolean")
    return {"version": version, "sha256": sha256.lower(), "set_latest": latest}


def manifest(text):
    data = json.loads(text)
    if not isinstance(data, dict) or set(data) != {"version", "sha256", "set_latest"}:
        raise ValueError("Invalid release.json fields")
    return validate(**{
        "version": data["version"], "sha256": data["sha256"],
        "latest": data["set_latest"], "stable": True
    })


def should_publish(old, new):
    if old is None:
        return False  # Adding the initial reviewed manifest is not a release.
    before, after = numeric_version(old["version"]), numeric_version(new["version"])
    if after < before:
        raise ValueError("Refusing automatic version downgrade")
    if after == before:
        if old["sha256"] != new["sha256"]:
            raise ValueError("Checksum changed for the same version; review and publish manually")
        return False
    return True


def upstream_candidate(text, current):
    # Nixpkgs pins a SOURCE archive, not the binary ZIP we publish.
    # Treat its version as a notification hint. Never use its hash.
    matches = re.findall(r'^\s*version\s*=\s*"([0-9]+\.[0-9]+\.[0-9]+)"\s*;', text, re.MULTILINE)
    if len(matches) != 1:
        raise ValueError("Expected exactly one stable Nixpkgs version")
    return matches[0] if numeric_version(matches[0]) > numeric_version(current) else ""


def old_manifest(commit):
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Invalid previous Git revision")
    if commit == "0" * 40:
        return None
    subprocess.run(["git", "cat-file", "-e", f"{commit}^{{commit}}"], check=True)
    paths = subprocess.check_output(["git", "ls-tree", "--name-only", commit, "--", "release.json"], text=True)
    if not paths.strip():
        return None
    previous = subprocess.check_output(["git", "show", f"{commit}:release.json"], text=True)
    return manifest(previous)


def resolve():
    event = os.environ["EVENT"]
    current = manifest(Path("release.json").read_text())
    publish = False
    if event == "workflow_dispatch":
        latest = os.environ["MANUAL_LATEST"]
        if latest not in ("true", "false"):
            raise ValueError("Unexpected boolean input")
        current = validate(os.environ["MANUAL_VERSION"], os.environ["MANUAL_SHA256"], latest == "true")
        publish = True
    elif event == "push":
        publish = should_publish(old_manifest(os.environ["BEFORE"]), current)
    elif event != "pull_request":
        raise ValueError("Unexpected GitHub event")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        print(f"version={current['version']}", file=output)
        print(f"sha256={current['sha256']}", file=output)
        print(f"latest={str(current['set_latest']).lower()}", file=output)
        print(f"publish={str(publish).lower()}", file=output)


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["resolve"]:
            resolve()
        elif len(sys.argv) == 3 and sys.argv[1] == "candidate":
            current = manifest(Path("release.json").read_text())
            print(upstream_candidate(Path(sys.argv[2]).read_text(), current["version"]))
        else:
            raise ValueError("Expected resolve or candidate FILE")
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        print(f"Release metadata error: {exc}", file=sys.stderr)
        sys.exit(1)
