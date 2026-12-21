"""Create or reconstruct an immutable dense archive in a new destination."""

import argparse
import os
import shutil
import tempfile
from pathlib import Path

from sss.records import file_sha256

from .dense_history import check_horizon, verify_inputs
from .stage_pairs import require


def files(folder, pin):
    path = folder / "source.sha256"
    require(
        path.is_file() and not path.is_symlink() and file_sha256(path) == pin,
        "Manifest mismatch",
    )
    lines = path.read_text().splitlines()
    mapping = {line[66:]: line[:64] for line in lines}
    require(len(mapping) == len(lines), "Duplicate record")
    return mapping


def transfer(parent, child, dest, old_pin, new_pin, end, restore=False):
    prev = end - 64
    check_horizon(end, bool(end & (end - 1)))

    def validate(path, pin, n):
        verify_inputs(path, pin, n, interim=bool(n & (n - 1)))

    require(not os.path.lexists(dest), "Destination exists")
    validate(parent, old_pin, prev)
    if not restore:
        validate(child, new_pin, end)
    old = files(parent, old_pin)
    current = files(child, new_pin)
    history = {k for k in old if k.startswith("r")}
    require(all(current.get(k) == old[k] for k in history), "Different prior history")
    want = {"baseline.json", "head.json", "slot0.pt", "slot0.sha256"} | {
        f"r{r:06d}/{name}.json"
        for r in range(1, end + 1)
        for name in ("training", "assessment")
    }
    require(set(current) == want, "Unexpected archive layout")
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / "view"
        stage.mkdir()
        for k, sig in [("source.sha256", new_pin), *current.items()]:
            if k in history and not restore:
                continue
            root = parent if k in history else child
            src = root / k
            require(
                src.resolve() == src.absolute()
                and src.is_file()
                and src.stat().st_nlink == 1
                and not src.stat().st_mode & 0o222,
                "Invalid file",
            )
            out = stage / k
            out.parent.mkdir(exist_ok=True)
            shutil.copyfile(src, out)
            require(file_sha256(out) == sig and file_sha256(src) == sig, "Copy changed")
            out.chmod(0o400)
        if restore:
            validate(stage, new_pin, end)
        require(
            files(parent, old_pin) == old and files(child, new_pin) == current,
            "Manifest changed",
        )
        require(not os.path.lexists(dest), "Destination exists")
        stage.rename(dest)
    for p in dest.glob("r??????"):
        p.chmod(0o500)
    dest.chmod(0o500)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for key in ("parent", "child", "dest"):
        p.add_argument(key, type=Path)
    p.add_argument("old_pin")
    p.add_argument("new_pin")
    p.add_argument("end", type=int)
    p.add_argument("--restore", action="store_true")
    transfer(**vars(p.parse_args()))
