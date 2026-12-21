"""Read committed dense slots after a zero-score event. Never write into a run."""

import hashlib
import json
import shutil
import sys
import time
from pathlib import Path


def zeroes(data):
    return [
        k
        for k in ("weather", "tool_pair", "tool_box")
        if data["scores"]["ascii." + k]["passed"] == 0
        and [ok for skill, ok in data["fresh"].values() if skill == k] == [False] * 8
    ]


def capture(root, out, n):
    if root.resolve() in (out.resolve(), *out.resolve().parents):
        raise ValueError("Destination inside training tree")
    head = root / "head.json"
    slot = f"slot{n % 2}"
    meta = head.read_bytes()
    if json.loads(meta)["slot"] != slot:
        return False
    record = root / f"r{n:06d}" / "assessment.json"
    data = json.loads(record.read_bytes())
    if data["row"]["round"] != n or not zeroes(data):
        return False
    proof = root / (slot + ".sha256")
    side = proof.read_bytes()
    sig, name = side.decode().split()
    src = root / (slot + ".pt")
    if name != src.name or src.is_symlink() or src.stat().st_size > 400000000:
        raise ValueError("Invalid source")
    partial = out / "pending"
    partial.mkdir(mode=0o700)
    dst = partial / name
    with src.open("rb") as a, dst.open("xb") as b:
        shutil.copyfileobj(a, b, length=1024 * 1024)
    with dst.open("rb") as f:
        actual = hashlib.file_digest(f, "sha256").hexdigest()
    if actual != sig or proof.read_bytes() != side or head.read_bytes() != meta:
        raise ValueError("Unstable source")
    (partial / proof.name).write_bytes(side)
    (partial / head.name).write_bytes(meta)
    (partial / record.name).write_bytes(record.read_bytes())
    (partial / "event.json").write_text(
        json.dumps({"seed": int(root.name), "round": n, "skills": zeroes(data)})
    )
    for p in partial.iterdir():
        p.chmod(0o400)
    partial.chmod(0o500)
    partial.rename(out / "sealed")
    print(root.name, n, zeroes(data), sig, flush=True)
    return True


def capacity(out):
    free = int(Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0])
    return free >= 18 * 1024**2 and shutil.disk_usage(out).free >= 4 * 1024**3


def watch(folder, log, out):
    if any(out.iterdir()):
        raise ValueError("Use empty private output")
    seed = None
    deadline = time.monotonic() + 1000
    with log.open() as f:
        while time.monotonic() < deadline:
            pos = f.tell()
            line = f.readline()
            if not line.endswith("\n"):
                f.seek(pos)
                time.sleep(0.25)
                continue
            if line.startswith("VERIFIED "):
                seed = int(line.split()[1])
            elif line.startswith("METRIC ") and seed in (4201, 4202, 4203):
                n = json.loads(line[7:])["round"]
                root = folder / str(seed)
                if (root / f"r{n + 2:06d}").exists():
                    continue
                if not capacity(out):
                    raise RuntimeError("Reserve reached")
                if capture(root, out, n):
                    return
            elif line.startswith("DONE 4203 "):
                break
    print("No captured event")


if __name__ == "__main__":
    watch(*map(Path, sys.argv[1:]))
