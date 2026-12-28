"""Exercise a SHA-256 baseline in a disposable directory of synthetic files."""

import hashlib
import re
import tempfile
from pathlib import Path


SAMPLES = {
    "employee.txt": b"Employee Database\n",
    "server.conf": b"Server Configuration\n",
    "policy.txt": b"Security Policy Version 1\n",
    "application.conf": b"Application Settings\n",
}

# Reference values from evidence/manifest.png.
REFERENCE = {
    "employee.txt": "dde7d80da3450e2b1d7e5c6af438d0aa9037ccd41fff91d45b57783e5e3fbff6",
    "server.conf": "0aaeb670ca2014c3189b18e7449ad05da330f430fe01c8257f1c8b9c3c32d76f",
    "policy.txt": "46fdb5915581a2fec90689787717c84c52bf8d60f9dfd046af5295711ccd7ef3",
    "application.conf": "e57a4a5f5021a323f53af1203306540d174d8538f752ff6c1391a8b07b73181b",
}


def inventory(directory):
    """Hash regular files in the flat lab directory. Reject unexpected entry types."""
    hashes = {}
    for path in directory.iterdir():
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Unsupported entry: {path.name}")
        with path.open("rb") as stream:
            hashes[path.name] = hashlib.file_digest(stream, "sha256").hexdigest()
    return hashes


def verify(directory, baseline):
    """Compare a flat directory with a nonempty filename-to-SHA-256 mapping."""
    if not isinstance(baseline, dict) or not baseline:
        raise ValueError("Expected a nonempty baseline")
    for name, digest in baseline.items():
        if not isinstance(name, str) or name in ("", ".", "..") or any(
            char in name for char in "/\\:\0"
        ):
            raise ValueError("Expected a plain filename")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", digest):
            raise ValueError(f"Invalid SHA-256 digest for {name}")

    current = inventory(directory)
    statuses = {}
    for name, digest in baseline.items():
        if name not in current:
            statuses[name] = "missing"
        elif current[name] == digest.lower():
            statuses[name] = "unchanged"
        else:
            statuses[name] = "modified"
    for name in current.keys() - baseline.keys():
        statuses[name] = "untracked"
    return statuses


def check(directory, baseline, expected):
    statuses = verify(directory, baseline)
    for name, status in sorted(statuses.items()):
        print(f"  {name}: {status}")
    if statuses != expected:
        raise SystemExit("Unexpected integrity results")


def main():
    with tempfile.TemporaryDirectory() as temp:
        directory = Path(temp) / "monitored"
        directory.mkdir()
        for name, data in SAMPLES.items():
            (directory / name).write_bytes(data)

        baseline = inventory(directory)
        if baseline != REFERENCE:
            raise SystemExit("Baseline differs from the original manifest")
        print("Baseline: 4/4 reference hashes matched")
        clean = dict.fromkeys(SAMPLES, "unchanged")
        check(directory, baseline, clean)

        print("Simulated changes")
        with (directory / "server.conf").open("ab") as stream:
            stream.write(b"Unauthorized administrator account added\n")
        (directory / "policy.txt").unlink()
        (directory / "backdoor.txt").write_bytes(b"Malicious content\n")
        incident = {
            **clean,
            "server.conf": "modified",
            "policy.txt": "missing",
            "backdoor.txt": "untracked",
        }
        check(directory, baseline, incident)

        print("Server restored, employee sample edited")
        (directory / "server.conf").write_bytes(SAMPLES["server.conf"])
        (directory / "employee.txt").write_bytes(b"Employee DatabasE\n")
        restored = {**incident, "server.conf": "unchanged", "employee.txt": "modified"}
        check(directory, baseline, restored)
    print("All integrity checks passed. Temporary files removed.")


if __name__ == "__main__":
    main()
