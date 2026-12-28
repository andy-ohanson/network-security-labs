"""Reproduce the Kali terminal digests using explicit Linux line endings."""

import hashlib


DOCUMENT = b"This is an important security document.\n"

# Transcribed from evidence/four-digests.png, including the wrapped SHA-512 line.
EXPECTED = {
    "md5": "271aa03354c4bef1f18e6ad7abef793b",
    "sha1": "52eea139d376dd4e7700af1cfbd51b1929a711a6",
    "sha256": "f698fca67d1e35662bf1c886985b88ca62ad559af1bbf0d46287bd0fbccf30db",
    "sha512": (
        "26a38c21cb40443e239ba44372cdcfd7362e756e2f2feeb0f869cb950338912dfac8198bb15f8"
        "ad7b77bc53139f9e62ece90c1ab1ace477bc65ed6261b1d64d5"
    ),
}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def compare(label, before, after, expected):
    original = sha256(before)
    changed = sha256(after)
    if changed != expected or original == changed:
        raise SystemExit(f"Unexpected digest for {label}")
    # XOR sets a bit wherever the two outputs differ.
    distance = (int(original, 16) ^ int(changed, 16)).bit_count()
    print(f"{label}: {distance}/256 bits changed ({distance / 256:.2%})")
    print(f"  {changed}")
    return distance


def main():
    for algorithm, expected in EXPECTED.items():
        digest = hashlib.new(algorithm, DOCUMENT).hexdigest()
        if digest != expected:
            raise SystemExit(f"{algorithm} differs from the report")
        print(f"{algorithm} ({len(digest) * 4} bits): {digest}")

    repeats = [sha256(DOCUMENT) for _ in range(3)]
    if repeats != [EXPECTED["sha256"]] * 3:
        raise SystemExit("Repeated SHA-256 checks failed")
    print("SHA-256: 3/3 identical runs")

    compare(
        "Period to @", DOCUMENT, DOCUMENT.replace(b".", b"@"),
        "a8f627abd6c65a9789864927a7d8997bc34974081a3e991f5f12fc95f5e63fe3",
    )
    if sha256(b"hello\n") != "5891b5b522d5df086d0ff0b110fbd9d21bb4fc7163af34d08286a2e846f6be03":
        raise SystemExit("Unexpected lowercase sample digest")
    compare(
        "Lowercase to uppercase H", b"hello\n", b"Hello\n",
        "66a045b452102c59d840ec097d59d9467e13a3f34f6494e539ffd32c1bb35f18",
    )
    compare(
        "Trailing space", b"hello\n", b"hello \n",
        "9d8453505bdc6f269678e16b3e56c2a2948a41f2c792617cc9611ed363c95b63",
    )


if __name__ == "__main__":
    main()
