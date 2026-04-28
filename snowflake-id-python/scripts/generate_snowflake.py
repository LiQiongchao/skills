#!/usr/bin/env python3
"""Generate MyBatis-Plus style Snowflake IDs."""

from __future__ import annotations

import argparse
import threading
import time
from dataclasses import dataclass


def _current_millis() -> int:
    return int(time.time() * 1000)


@dataclass(frozen=True)
class SnowflakeConfig:
    epoch: int = 1288834974657  # Common Snowflake epoch
    datacenter_bits: int = 5
    worker_bits: int = 5
    sequence_bits: int = 12

    @property
    def max_datacenter_id(self) -> int:
        return (1 << self.datacenter_bits) - 1

    @property
    def max_worker_id(self) -> int:
        return (1 << self.worker_bits) - 1

    @property
    def sequence_mask(self) -> int:
        return (1 << self.sequence_bits) - 1

    @property
    def worker_shift(self) -> int:
        return self.sequence_bits

    @property
    def datacenter_shift(self) -> int:
        return self.sequence_bits + self.worker_bits

    @property
    def timestamp_shift(self) -> int:
        return self.sequence_bits + self.worker_bits + self.datacenter_bits


class SnowflakeGenerator:
    def __init__(
        self,
        datacenter_id: int,
        worker_id: int,
        *,
        config: SnowflakeConfig | None = None,
    ) -> None:
        self.config = config or SnowflakeConfig()
        if not (0 <= datacenter_id <= self.config.max_datacenter_id):
            raise ValueError(
                f"datacenter_id must be 0..{self.config.max_datacenter_id}, got {datacenter_id}"
            )
        if not (0 <= worker_id <= self.config.max_worker_id):
            raise ValueError(
                f"worker_id must be 0..{self.config.max_worker_id}, got {worker_id}"
            )

        self.datacenter_id = datacenter_id
        self.worker_id = worker_id
        self.sequence = 0
        self.last_timestamp = -1
        self._lock = threading.Lock()

    def _wait_next_millis(self, last_timestamp: int) -> int:
        ts = _current_millis()
        while ts <= last_timestamp:
            time.sleep(0.0001)
            ts = _current_millis()
        return ts

    def next_id(self) -> int:
        with self._lock:
            timestamp = _current_millis()
            if timestamp < self.last_timestamp:
                # Guard against minor clock rollback by waiting.
                timestamp = self._wait_next_millis(self.last_timestamp)

            if timestamp == self.last_timestamp:
                self.sequence = (self.sequence + 1) & self.config.sequence_mask
                if self.sequence == 0:
                    timestamp = self._wait_next_millis(self.last_timestamp)
            else:
                self.sequence = 0

            self.last_timestamp = timestamp
            return (
                ((timestamp - self.config.epoch) << self.config.timestamp_shift)
                | (self.datacenter_id << self.config.datacenter_shift)
                | (self.worker_id << self.config.worker_shift)
                | self.sequence
            )

    def decode(self, value: int) -> dict[str, int]:
        sequence = value & self.config.sequence_mask
        worker_id = (value >> self.config.worker_shift) & self.config.max_worker_id
        datacenter_id = (value >> self.config.datacenter_shift) & self.config.max_datacenter_id
        timestamp = (value >> self.config.timestamp_shift) + self.config.epoch
        return {
            "timestamp_ms": timestamp,
            "datacenter_id": datacenter_id,
            "worker_id": worker_id,
            "sequence": sequence,
        }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate MyBatis-Plus style Snowflake IDs."
    )
    parser.add_argument("--datacenter-id", type=int, default=1)
    parser.add_argument("--worker-id", type=int, default=1)
    parser.add_argument("--count", type=int, default=1)
    parser.add_argument("--decode", type=int, default=None)
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    gen = SnowflakeGenerator(
        datacenter_id=args.datacenter_id,
        worker_id=args.worker_id,
    )

    if args.decode is not None:
        print(gen.decode(args.decode))
        return

    if args.count < 1:
        raise SystemExit("--count must be >= 1")

    for _ in range(args.count):
        print(gen.next_id())


if __name__ == "__main__":
    main()
