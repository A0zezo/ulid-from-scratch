"""ULIDs: 128-bit identifiers written in Crockford base32, time first so they sort by creation.

A ULID is 26 characters: 10 for a 48-bit millisecond timestamp, then 16 for 80 bits of randomness.
Crockford's alphabet leaves out I, L, O and U, so a ULID cannot spell a confusing word, and decoding
accepts the look-alikes I and L as 1 and O as 0. Lexicographic order matches creation order, which is
the whole point: database keys stay sorted without a separate index.
"""
from __future__ import annotations

import os
import time

ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
_DECODE = {char: index for index, char in enumerate(ALPHABET)}
_DECODE.update({"I": 1, "L": 1, "O": 0})          # Crockford's confusable characters
TIME_CHARS = 10
RANDOM_CHARS = 16
_MAX_RANDOM = (1 << 80) - 1
_MAX_TIME = (1 << 48) - 1


def _encode(value: int, length: int) -> str:
    chars = []
    for _ in range(length):
        chars.append(ALPHABET[value & 0x1F])
        value >>= 5
    if value:
        raise ValueError("value does not fit in the requested number of characters")
    return "".join(reversed(chars))


def _decode(text: str) -> int:
    value = 0
    for char in text:
        try:
            digit = _DECODE[char]
        except KeyError:
            raise ValueError(f"invalid ULID character {char!r}") from None
        value = (value << 5) | digit
    return value


def encode_time(milliseconds: int) -> str:
    if not isinstance(milliseconds, int) or isinstance(milliseconds, bool):
        raise TypeError("timestamp must be an int of milliseconds")
    if not 0 <= milliseconds <= _MAX_TIME:
        raise ValueError("timestamp must fit in 48 bits")
    return _encode(milliseconds, TIME_CHARS)


def decode_time(text: str) -> int:
    if not isinstance(text, str) or len(text) < TIME_CHARS:
        raise ValueError("need at least the first 10 characters")
    return _decode(text[:TIME_CHARS])


def new(timestamp_ms: int | None = None, randomness: int | None = None) -> str:
    """Build one ULID. Both parts can be supplied, which is what makes tests deterministic."""
    stamp = int(time.time() * 1000) if timestamp_ms is None else timestamp_ms
    noise = int.from_bytes(os.urandom(10), "big") if randomness is None else randomness
    if not 0 <= noise <= _MAX_RANDOM:
        raise ValueError("randomness must fit in 80 bits")
    return encode_time(stamp) + _encode(noise, RANDOM_CHARS)


def parse(text: str) -> tuple[int, int]:
    """Return (timestamp_ms, randomness)."""
    if not isinstance(text, str):
        raise TypeError("a ULID is a string")
    if len(text) != TIME_CHARS + RANDOM_CHARS:
        raise ValueError(f"a ULID is 26 characters, got {len(text)}")
    return _decode(text[:TIME_CHARS]), _decode(text[TIME_CHARS:])


class ULIDGenerator:
    """Generates ULIDs that stay strictly increasing even within one millisecond."""

    def __init__(self):
        self._last_time = -1
        self._last_random = -1

    def next(self, timestamp_ms: int | None = None) -> str:
        stamp = int(time.time() * 1000) if timestamp_ms is None else int(timestamp_ms)
        if stamp < self._last_time:
            raise ValueError("clock went backwards; refusing to break the ordering")
        if stamp == self._last_time:
            self._last_random += 1
            if self._last_random > _MAX_RANDOM:
                stamp += 1
                self._last_random = int.from_bytes(os.urandom(10), "big")
        else:
            self._last_random = int.from_bytes(os.urandom(10), "big")
        self._last_time = stamp
        return encode_time(stamp) + _encode(self._last_random, RANDOM_CHARS)
