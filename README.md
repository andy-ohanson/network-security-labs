# Network security labs

I investigate file changes using Kali Linux, SHA-256 and Python. In this lab, I verified **four baseline hashes**, detected a modified configuration and a missing policy, then found an untracked file by comparing filenames.

## Project index

| Lab | Skills | Key finding |
| --- | --- | --- |
| [03 — Hash functions and file integrity](labs/03-hash-functions-file-integrity/README.md) | Linux command line, incident triage, Python automation, unit testing | A one-bit input change flipped **122 of 256** SHA-256 output bits. Restoring the server file returned it to a match. [Verified results](labs/03-hash-functions-file-integrity/results/findings.md) |

## Quick start

From the repository root, use PowerShell or a Linux shell with Python 3.12 and a writable temporary directory. Use `python3` if that is your Python executable. The scripts and tests use the standard library.

```sh
cd labs/03-hash-functions-file-integrity
python scripts/hash_experiments.py
python scripts/file_integrity.py
python -m unittest discover -s tests -v
```

The original lab used Kali Linux command-line tools. The later Python scripts reproduce the hashes from sample bytes and check file status in a disposable directory. The [test workflow](.github/workflows/tests.yml) targets Windows and Ubuntu. Local verification used Windows.

## Security implications

An attacker with write access to both the files and the baseline could hide a change. Protect the baseline separately and compare filenames to detect additions. This lab checks a flat directory at specific moments. It cannot identify who changed a file or detect a change reversed between scans. [Security notes](labs/03-hash-functions-file-integrity/docs/security.md)
