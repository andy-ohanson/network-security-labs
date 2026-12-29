# Verified findings

## Original Kali Linux evidence

The screenshots are cropped terminal excerpts extracted from the completed Word report. The crops retain the original command and output pixels and omit the surrounding desktop and document. Long hashes and filenames wrap across terminal lines.

| Check | Expected behavior | Observed result |
| --- | --- | --- |
| [Four algorithms](../evidence/four-digests.png) | Fixed output length for each algorithm | MD5 produced 32 hex digits, SHA-1 produced 40, SHA-256 produced 64 and SHA-512 produced 128. |
| [Repeat and edit](../evidence/repeat-and-edit.png) | Identical bytes give identical hashes | All three SHA-256 values matched. Replacing the period with an at sign changed the output. |
| [Case and space](../evidence/case-and-space.png) | Each byte sequence can be checked independently | Lowercase, initial uppercase and a trailing space produced three distinct digests. |
| [Initial verification](../evidence/baseline.png) | Every manifest entry matches | Four entries returned `OK`. |
| [Incident check](../evidence/verification.png) | One mismatch and one missing file | Two entries returned `OK`. The server digest differed and the policy lookup reported a missing path. |
| [Inventory](../evidence/inventory.png) | A new path appears outside the baseline | The listing included `backdoor.txt` alongside the manifest itself. Only the former was an unexpected sample file. |
| [Restoration](../evidence/restoration.png) | Restored server bytes match the baseline | The server returned `OK`. The employee sample now failed, the policy remained missing and the application still matched. |

## Portfolio reproduction

Both Python scripts exited successfully on 26 December 2026 using Python 3.12.3 on Windows. The inputs were reconstructed from the report with an explicit line feed (`\n`) after each sample, matching the Linux shell output. The scripts checked all four document digests, all four baseline hashes and the edited sample digests against the terminal values.

The 40-byte document contained `This is an important security document.\n`. The [hash script](../scripts/hash_experiments.py) includes the full reference digests. It computed SHA-256 three times with identical results and counted the set bits in the exclusive OR of each original and edited digest.

| Input change | Changed SHA-256 bits | Fraction |
| --- | ---: | ---: |
| Final period to at sign | 126 / 256 | 49.22% |
| `hello\n` to `Hello\n` | 122 / 256 | 47.66% |
| Space before the line feed in `hello\n` | 138 / 256 | 53.91% |

The [integrity script](../scripts/file_integrity.py) kept the baseline in memory and compared the current inventory to it. Each stage matched the expected status for every path.

| File | Initial | Simulated incident | Server restored and employee edited |
| --- | --- | --- | --- |
| `employee.txt` | Unchanged | Unchanged | Modified |
| `server.conf` | Unchanged | Modified | Unchanged |
| `policy.txt` | Unchanged | Missing | Missing |
| `application.conf` | Unchanged | Unchanged | Unchanged |
| `backdoor.txt` | Absent | Untracked | Untracked |

## Automated checks

On 26 December 2026, all 16 unit tests passed locally on Windows with Python 3.12.3 and again with Python 3.12.14. The tests cover known hash values, repeated inputs, bit differences, incorrect references, file changes, recovery and read errors. The malformed baseline cases exercise the in-memory mapping, including empty input, invalid names and incorrect digest lengths or characters. The script does not parse a manifest file.

On 28 December 2026, GitHub Actions ran the Python unit tests on [Windows](https://github.com/andy-ohanson/network-security-labs/actions/runs/52412815269/job/162128817582) and [Ubuntu](https://github.com/andy-ohanson/network-security-labs/actions/runs/52412815269/job/162128817860). Both jobs passed all 16 tests. These checks covered the portfolio scripts. The original Kali Linux results come from the terminal captures above.

## Evidence limits

The report uses both `employees.txt` and `employee.txt`. The manifest and terminal checks use the singular name, which the scripts follow. The final screenshot shows a failed employee check but omits the edit command. The Python run independently tested the reported capitalization change.

The report describes permission and timestamp changes without corresponding terminal output. Those checks remain unverified. The supplied materials contained a report with screenshots and no original scripts or standalone sample files. The original Kali Linux environment and its tool versions were unavailable for a fresh run.
