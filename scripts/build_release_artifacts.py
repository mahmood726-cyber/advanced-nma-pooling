"""Build the source distribution and wheel for the nma-pool package.

This wraps ``python -m build`` so the local maintainer flow and the release
workflow share a single, deterministic entry point for producing the
distribution artifacts consumed by ``release_manifest.py``.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--outdir",
        type=Path,
        default=Path("dist"),
        help="Directory to write the built sdist and wheel into.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    repo_root = Path(__file__).resolve().parents[1]
    outdir = args.outdir.resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable,
        "-m",
        "build",
        "--sdist",
        "--wheel",
        "--outdir",
        str(outdir),
        str(repo_root),
    ]
    proc = subprocess.run(cmd, check=False)
    if proc.returncode != 0:
        return proc.returncode

    print(f"Built release artifacts into: {outdir}")
    for path in sorted(outdir.glob("nma_pool-*")):
        print(f"  {path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
