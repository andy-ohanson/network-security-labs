# Hash functions and file integrity

How can an analyst tell which files changed during a suspected intrusion? In a Kali Linux lab, I recorded SHA-256 hashes for four sample files, simulated changes and checked the files against the original manifest. **Two files matched, one configuration changed and one policy was missing.** Comparing filenames also revealed a new file that the checksum command skipped.

[Original terminal output](evidence/verification.png) · [Verified findings](results/findings.md) · [Security implications](docs/security.md)

## Quick start

From the lab directory, run these commands in PowerShell or a Linux shell with Python 3.11 or later. Use `python3` if needed. The scripts require only the standard library and a writable temporary directory.

```sh
python scripts/hash_experiments.py
python scripts/file_integrity.py
python -m unittest discover -s tests -v
```

The [hash script](scripts/hash_experiments.py) checks the original digests and prints the bit differences. The [integrity script](scripts/file_integrity.py) creates sample files, checks all three stages and removes the temporary directory. Both exit with an error on a mismatch. The tests cover [hash calculations](tests/test_hash_experiments.py) and [file status and invalid baselines](tests/test_file_integrity.py).

## My contribution

I ran the command-line experiments, captured the terminal output and interpreted the results for a course lab. I used the course's sample scenario and synthetic data. The Python scripts were developed later for this portfolio to reproduce the checks and automate the inventory comparison.

**Technical skills** include Linux checksum utilities, SHA-256 baseline verification, incident triage, Python file handling and automated regression testing.

## Investigation

1. **Compare algorithms.** I hashed the same 40-byte document with MD5, SHA-1, SHA-256 and SHA-512. The outputs ranged from 128 to 512 bits. [Four digests](evidence/four-digests.png)
2. **Test repeatability.** Three SHA-256 runs on unchanged bytes matched. Replacing the final period with an at sign changed the digest. A separate test showed the effect of capitalization and a trailing space. [Repeated runs](evidence/repeat-and-edit.png) · [Small edits](evidence/case-and-space.png)
3. **Establish a baseline.** I recorded each expected filename and SHA-256 digest in a manifest and verified all four entries before the simulation. [Manifest](evidence/manifest.png) · [Clean check](evidence/baseline.png)
4. **Simulate a change.** I appended a line to the server configuration, deleted the policy and added a text file named `backdoor.txt`. The name represents a simulated incident. The file contained only sample text. [Commands and listing](evidence/simulated-changes.png)
5. **Investigate and verify recovery.** I ran `sha256sum -c` again, compared the manifest against the directory listing and restored the original configuration bytes. [Inventory comparison](evidence/inventory.png) · [Recovery check](evidence/restoration.png)

## How verification works

The Python script checks the starting hashes against the original manifest values and keeps the verified baseline in memory. It compares both sets of filenames and checks the hashes of shared files. A malformed baseline or read error stops the check.

```mermaid
flowchart TD
    A["Known-good sample files"] --> B["Compute SHA-256 per filename"]
    B --> C{"Matches recorded reference?"}
    C -->|No| D["Stop and investigate"]
    C -->|Yes| E["Trusted baseline in memory"]
    F["Current directory"] --> G["List files and hash their contents"]
    E --> H{"Compare filenames"}
    G --> H
    H -->|Baseline only| I["Missing"]
    H -->|Directory only| J["Untracked"]
    H -->|Both| K{"SHA-256 matches?"}
    K -->|Yes| L["Unchanged"]
    K -->|No| M["Modified"]
```

## Verified results

| File | Before | After the simulation | Evidence |
| --- | --- | --- | --- |
| `employee.txt` | Matched | Matched | [Checksum output](evidence/verification.png) |
| `application.conf` | Matched | Matched | [Checksum output](evidence/verification.png) |
| `server.conf` | Matched | Modified | [Failed checksum](evidence/verification.png) |
| `policy.txt` | Matched | Missing | [File lookup error](evidence/verification.png) |
| `backdoor.txt` | Absent | Untracked | [Directory comparison](evidence/inventory.png) |

The later Python run measured the avalanche effect. Changing the first letter of `hello` to uppercase flipped one input bit and changed **122 of 256 output bits**. Replacing the period with an at sign changed **126 bits** and inserting a trailing space changed **138 bits**. [Measurements and evidence limits](results/findings.md)

## Security implications and limitations

A content hash can flag a change relative to a trusted reference. Protect the manifest separately from the monitored files. A checksum check alone skips new files, so compare the directory inventory against the baseline too.

The demonstration checks regular files in one directory. It cannot establish intent, attribute changes or detect edits reversed between checks. It does not track permissions or timestamps. MD5 and SHA-1 are included for historical comparison. [Security notes](docs/security.md)

The screenshots document the original Kali Linux experiments. For the later Python automation, **all 16 unit tests passed on each platform** in GitHub Actions on [Windows](https://github.com/andy-ohanson/network-security-labs/actions/runs/52412815269/job/162128817582) and [Ubuntu](https://github.com/andy-ohanson/network-security-labs/actions/runs/52412815269/job/162128817860).
