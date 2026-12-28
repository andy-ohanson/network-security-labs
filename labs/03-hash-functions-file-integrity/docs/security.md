# Security implications and limitations

## Choosing a hash

A digest is a fixed-length summary of the input bytes. The same algorithm applied to the same bytes produces the same result. A line ending, a case change or a trailing space can change that result. Three observations near half the output bits illustrate the avalanche effect. They provide a small sample of behavior.

MD5 and SHA-1 appear here for historical comparison. Both have known collision weaknesses. Use SHA-256 or SHA-512 for new file integrity checks that require collision resistance. [MD5 security considerations](https://www.rfc-editor.org/rfc/rfc6151) · [NIST hash policy](https://csrc.nist.gov/projects/hash-functions/nist-policy-on-hash-functions)

## Protecting the reference

A baseline is useful only if the initial files are known to be good and the reference remains trustworthy. In the lab, the manifest sat alongside the files. Someone able to rewrite both could conceal a change. The Python demonstration keeps its baseline in memory for one run.

For an operational check, build the baseline from an approved release. Store it separately with restricted write access. Verify a digital signature against a trusted public key or use a keyed message authentication code with a protected secret. Review changes before accepting a new baseline.

## Interpreting a finding

- **Modified** means the current bytes differ from the reference. Investigate the change history and authorized maintenance.
- **Missing** means the expected path is absent. A rename can produce a missing path and an untracked path together. Check read errors separately. The original policy check explicitly reported a missing file.
- **Untracked** means a path exists outside the approved inventory. Investigate its purpose and origin. A filename alone cannot establish malicious intent.
- **Unchanged** means the bytes matched at the time of the check. A file could have changed and been restored between checks.

The checksum utility reads the entries listed in the manifest. Finding additions requires comparing the current names against the approved names. [SHA-256 checksum verification manual](https://man7.org/linux/man-pages/man1/sha256sum.1.html)

The demonstration covers a flat directory of regular files. It rejects symbolic links and subdirectories and stops on read errors. A production monitor would also need a policy for recursion, permissions, ownership, concurrent changes and alert retention. Content hashing alone leaves those metadata and timing questions open.
