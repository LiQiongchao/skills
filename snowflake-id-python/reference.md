# Reference: MyBatis-Plus Style Snowflake

## Bit Layout

`0 | timestamp(41) | datacenter(5) | worker(5) | sequence(12)`

- `timestamp`: milliseconds since custom epoch
- `datacenter`: `0..31`
- `worker`: `0..31`
- `sequence`: `0..4095` per millisecond per node

## Notes

- This layout mirrors common Java Snowflake implementations used by MyBatis-Plus style ID workers.
- IDs are `int64` positive range when sign bit is 0.
- Python integers are unbounded, but output remains within Snowflake 64-bit structure.

## Typical Integration Snippet

```python
from scripts.generate_snowflake import SnowflakeGenerator

gen = SnowflakeGenerator(datacenter_id=1, worker_id=1)
new_id = gen.next_id()
print(new_id)
```

## Operational Guidance

- Assign unique `(datacenter_id, worker_id)` per process group.
- Keep host clocks synchronized (NTP).
- Avoid changing epoch once deployed.
