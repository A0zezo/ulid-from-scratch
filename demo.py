"""Generate ULIDs, show that they sort by time, and compare their shape with UUIDs."""
import uuid

from ulidlite import ULIDGenerator, decode_time, new, parse

base = 1_700_000_000_000
print("five ULIDs made in the same millisecond and one millisecond apart:")
values = [new(base, randomness=1000), new(base, randomness=2000), new(base, randomness=3000),
          new(base + 1, randomness=1000), new(base + 2, randomness=1000)]
for value in values:
    timestamp, randomness = parse(value)
    print(f"  {value}  ts={timestamp}  random={randomness}")
print(f"  sorted by string: {values == sorted(values)}")

print()
generator = ULIDGenerator()
monotonic = [generator.next(base) for _ in range(5)]
print("generator, five ULIDs inside one millisecond:")
for value in monotonic:
    print(f"  {value}")
print(f"  strictly increasing: {monotonic == sorted(monotonic) and len(set(monotonic)) == 5}")

print()
sample = new(base)
print(f"ULID: {sample}  ({len(sample)} chars)")
example_uuid = str(uuid.uuid4())
print(f"UUID: {example_uuid}  ({len(example_uuid)} chars)")
print(f"timestamp recovered: {decode_time(sample)} == {base}")

print()
print("time ordering across milliseconds, as strings:")
ordered = [new(base + step * 1000, randomness=0) for step in range(3)]
for value in ordered:
    print(f"  {value}")
print(f"  string order matches time order: {ordered == sorted(ordered)}")
