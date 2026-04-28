---
name: snowflake-id-python
description: Generate MyBatis-Plus style Snowflake IDs using Python. Use when users ask for snowflake id generation, distributed unique IDs, long integer IDs, or mybatis-plus compatible id behavior.
---

# Snowflake ID Python

## Purpose

Generate distributed 64-bit IDs in Python, aligned with common MyBatis-Plus Snowflake conventions:

- 1 bit sign (always 0)
- 41 bits timestamp (milliseconds since custom epoch)
- 5 bits datacenter id
- 5 bits worker id
- 12 bits sequence

Output is a positive integer suitable for Java `long` style usage.

## When To Use

Apply this skill when user asks for:

- Snowflake ID generation
- MyBatis-Plus style ID generation
- Distributed unique numeric IDs
- Ordered long integer IDs

## Workflow

Copy this checklist and keep exactly one item in progress.

```markdown
Progress:
- [ ] Confirm runtime and call style
- [ ] Confirm node configuration (datacenter_id, worker_id)
- [ ] Generate IDs with script or code snippet
- [ ] Optionally decode one sample for verification
- [ ] Return concise usage notes
```

### 1) Confirm runtime and call style

Default to Python 3.9+.

If user only needs quick output, run script:

`python scripts/generate_snowflake.py --count 5`

If user needs integration code, provide class usage snippet.

### 2) Confirm node configuration

Use defaults unless user specifies:

- `datacenter_id=1`
- `worker_id=1`

Must be in range `0..31`.

### 3) Generate IDs

Preferred utility script:

`python scripts/generate_snowflake.py --datacenter-id 1 --worker-id 1 --count 10`

### 4) Optional verification

Decode one generated id:

`python scripts/generate_snowflake.py --decode <id>`

### 5) Return usage notes

Always include:

- IDs are process-local monotonic by time and sequence.
- Cross-node uniqueness requires unique `(datacenter_id, worker_id)` pairs.
- If clock moves backwards, generator waits briefly then retries.

## Reference Files

- Detailed implementation: [reference.md](reference.md)
- Executable utility: [scripts/generate_snowflake.py](scripts/generate_snowflake.py)
