# Network security labs

I use network simulations and Python experiments to investigate how security controls behave. These labs cover firewall policy, packet reachability and file integrity.

## Project index

| Lab | Skills | Key finding |
| --- | --- | --- |
| [Cisco ASA firewall](labs/cisco-asa-firewall/README.md) | Packet Tracer, VLANs, static routes, ICMP inspection, access control lists | Inspection restored **4/4 replies** to the inside client. A server-initiated ping still timed out until an outside rule permitted the client's address. [Five recorded tests](labs/cisco-asa-firewall/results/connectivity-tests.md) |
| [03 — Hash functions and file integrity](labs/03-hash-functions-file-integrity/README.md) | Linux command line, incident triage, Python automation, unit testing | A one-bit input change flipped **122 of 256** SHA-256 output bits. Restoring the server file returned it to a match. [Verified results](labs/03-hash-functions-file-integrity/results/findings.md) |

## Hash Functions quick start

From the repository root, use PowerShell or a Linux shell with Python 3.12 and a writable temporary directory. Use `python3` if that is your Python executable. The scripts and tests use the standard library.

```sh
cd labs/03-hash-functions-file-integrity
python scripts/hash_experiments.py
python scripts/file_integrity.py
python -m unittest discover -s tests -v
```

The original lab used Kali Linux command-line tools. The later Python scripts reproduce the hashes from sample bytes and check file status in a disposable directory. I verified **four baseline hashes**, detected a modified configuration and a missing policy, then found an untracked file by comparing filenames.

All **16 unit tests passed** on each platform in the [GitHub Actions run](https://github.com/andy-ohanson/network-security-labs/actions/runs/52314510997) for commit `c0f75d7`. The [workflow](.github/workflows/tests.yml) runs the Hash Functions suite with Python 3.12 on [Windows](https://github.com/andy-ohanson/network-security-labs/actions/runs/52314510997/job/161793187772) and [Ubuntu](https://github.com/andy-ohanson/network-security-labs/actions/runs/52314510997/job/161793188379).

## File integrity limitations

An attacker with write access to both the files and the baseline could hide a change. Protect the baseline separately and compare filenames to detect additions. This lab checks a flat directory at specific moments. It cannot identify who changed a file or detect a change reversed between scans. [Security notes](labs/03-hash-functions-file-integrity/docs/security.md)
