"""Create a disposable read-only view of a verified dense parent history.

The view contains a separate baseline copy and links to history directories.
Checkpoints are not linked or copied here. It is not a sealed archive or a
complete training fork.
"""

import json
import os
import shutil
import stat
import sys
import tempfile
from pathlib import Path

from sss.records import canonical, file_sha256
from sss.suites.ascii_school.residual_report import require
from .dense_history import check_horizon, verify_inputs


def validate_parent(source, pin, end):
    check_horizon(end, bool(end & (end - 1)))
    require(source.resolve() == source.absolute(), "Parent path contains a link")
    verify_inputs(source, pin, end, interim=bool(end & (end - 1)))
    for directory in (source, *(source / f"r{n:06d}" for n in range(1, end + 1))):
        st = directory.lstat()
        require(
            stat.S_ISDIR(st.st_mode) and not st.st_mode & 0o222,
            "Parent history directory must be read-only",
        )


def verify_view(source, dest, pin, end):
    """Check parent bytes, receipt and every linked history directory."""
    require(source.is_absolute() and dest.is_absolute(), "Absolute paths required")
    require(dest.resolve() == dest.absolute(), "View path contains a link")
    validate_parent(source, pin, end)
    receipt_path = dest / "history-view.json"
    require(receipt_path.is_file() and not receipt_path.is_symlink(), "Invalid receipt")
    receipt = json.loads(receipt_path.read_bytes())
    require(
        receipt == {"schema": 1, "parent_end": end, "parent_manifest": pin},
        "Wrong history view receipt",
    )
    baseline = dest / "baseline.json"
    st = baseline.lstat()
    require(
        stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and not st.st_mode & 0o222
        and file_sha256(baseline) == file_sha256(source / "baseline.json"),
        "History baseline changed",
    )
    for n in range(1, end + 1):
        link = dest / f"r{n:06d}"
        require(
            link.is_symlink() and os.readlink(link) == str(source / link.name),
            "History view differs from parent",
        )


def create_view(source, dest, pin, end):
    source, dest = Path(source), Path(dest)
    require(source.is_absolute() and dest.is_absolute(), "Absolute paths required")
    require(not os.path.lexists(dest), "Destination exists")
    require(not dest.resolve().is_relative_to(source.resolve()), "View must be outside parent")
    validate_parent(source, pin, end)
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix="history-view-") as tmp:
        stage = Path(tmp) / "view"
        stage.mkdir(mode=0o700)
        shutil.copyfile(source / "baseline.json", stage / "baseline.json")
        (stage / "baseline.json").chmod(0o400)
        for n in range(1, end + 1):
            name = f"r{n:06d}"
            (stage / name).symlink_to(source / name, target_is_directory=True)
        (stage / "history-view.json").write_bytes(
            canonical({"schema": 1, "parent_end": end, "parent_manifest": pin})
        )
        verify_view(source, stage, pin, end)
        require(not os.path.lexists(dest), "Destination appeared")
        stage.rename(dest)


if __name__ == "__main__":
    operation, source, dest, pin, end = sys.argv[1:]
    if operation == "create":
        create_view(Path(source), Path(dest), pin, int(end))
    elif operation == "check":
        verify_view(Path(source), Path(dest), pin, int(end))
    else:
        raise ValueError("Use create or check")
