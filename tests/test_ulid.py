import pytest

from ulidlite import ULIDGenerator, decode_time, encode_time, new, parse

FIXED_TIME = 1_700_000_000_000


def test_shape_and_alphabet():
    value = new(FIXED_TIME, randomness=12345)
    assert len(value) == 26
    assert set(value) <= set("0123456789ABCDEFGHJKMNPQRSTVWXYZ")
    assert not set(value) & set("ILOU")


def test_round_trip():
    timestamp, randomness = parse(new(FIXED_TIME, randomness=2 ** 79))
    assert timestamp == FIXED_TIME
    assert randomness == 2 ** 79


def test_time_prefix_sorts_lexicographically():
    early = new(FIXED_TIME, randomness=2 ** 79)
    later = new(FIXED_TIME + 1, randomness=0)
    assert early < later


def test_known_timestamp_prefix():
    assert encode_time(0) == "0000000000"
    assert decode_time(encode_time(FIXED_TIME)) == FIXED_TIME
    assert encode_time(1) == "0000000001"


def test_generator_is_monotonic_in_one_millisecond():
    generator = ULIDGenerator()
    values = [generator.next(FIXED_TIME) for _ in range(50)]
    assert values == sorted(values)
    assert len(set(values)) == 50


def test_generator_rejects_a_backwards_clock():
    generator = ULIDGenerator()
    generator.next(FIXED_TIME)
    with pytest.raises(ValueError):
        generator.next(FIXED_TIME - 1)


def test_confusable_characters_decode():
    plain = new(FIXED_TIME, randomness=1)
    noisy = plain.replace("1", "I").replace("0", "O")
    assert parse(noisy) == parse(plain)


def test_errors():
    with pytest.raises(ValueError):
        parse("too-short")
    with pytest.raises(ValueError):
        parse("U" * 26)
    with pytest.raises(TypeError):
        parse(123)
    with pytest.raises(ValueError):
        encode_time(-1)
    with pytest.raises(ValueError):
        encode_time(1 << 48)
    with pytest.raises(ValueError):
        new(FIXED_TIME, randomness=-1)
    with pytest.raises(TypeError):
        encode_time("1700000000000")
