# ulid-from-scratch

ULIDs: 128-bit identifiers in 26 characters of Crockford base32, with the millisecond timestamp first so they sort by creation. Includes a generator that stays strictly increasing inside one millisecond, and decoding that tolerates the alphabet's look-alike characters.

## Layout

```
ulidlite/ulid.py     new, parse, encode_time, decode_time, ULIDGenerator
tests/test_ulid.py   8 tests
demo.py              the run below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
five ULIDs made in the same millisecond and one millisecond apart:
  01HF7YAT0000000000000000Z8  ts=1700000000000  random=1000
  01HF7YAT0000000000000001YG  ts=1700000000000  random=2000
  01HF7YAT0000000000000002XR  ts=1700000000000  random=3000
  01HF7YAT0100000000000000Z8  ts=1700000000001  random=1000
  01HF7YAT0200000000000000Z8  ts=1700000000002  random=1000
  sorted by string: True

generator, five ULIDs inside one millisecond:
  01HF7YAT006S7TBSKQGCR51NZN
  01HF7YAT006S7TBSKQGCR51NZP
  01HF7YAT006S7TBSKQGCR51NZQ
  01HF7YAT006S7TBSKQGCR51NZR
  01HF7YAT006S7TBSKQGCR51NZS
  strictly increasing: True

ULID: 01HF7YAT00KMCT8NK2QKB4VJ4A  (26 chars)
UUID: a43a7749-fef4-45d5-84e3-28e84db60b11  (36 chars)
timestamp recovered: 1700000000000 == 1700000000000

time ordering across milliseconds, as strings:
  01HF7YAT000000000000000000
  01HF7YATZ80000000000000000
  01HF7YAVYG0000000000000000
  string order matches time order: True
```

`python -m pytest -q`:

```
........                                                                 [100%]
8 passed in 0.01s
```

## What the numbers say

- A ULID is 26 characters against a UUID's 36, and string order matches creation order: five ULIDs made at milliseconds 0, 1 and 2 sort correctly as strings.
- Three ULIDs inside the same millisecond keep the same 10-character time prefix and differ only in the random part.
- The generator produced five strictly increasing ULIDs inside one millisecond, because it increments the random part instead of drawing a new one.
- Decoding accepts `I` for `1`, `L` for `1` and `O` for `0`, so a ULID typed by a human still parses.

## Limits

- No binary 16-byte form. If you need to store ULIDs compactly, encode that yourself.
- The generator refuses to run when the clock goes backwards rather than recovering, because silently reordering identifiers is worse than failing.
- The random part comes from `os.urandom`, but nothing here enforces the spec's full cryptographic-randomness rules across processes.
- Timestamps are milliseconds since the epoch, with no time zone handling and a 48-bit ceiling around the year 10889.
- `U` is rejected as input, which is correct for Crockford but means a ULID containing it is not a ULID.
