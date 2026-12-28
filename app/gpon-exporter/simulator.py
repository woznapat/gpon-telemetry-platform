"""Simulated GPON data source: realistic readings without real hardware."""

import random
import time

from datasource import DataSource, OntReading

OLT_REGIONS = {"olt-01": "north", "olt-02": "south"}


class SimulatedOnt:
    """One virtual ONT with its own stable baseline."""

    def __init__(self, olt: str, pon_port: str, ont_id: str, region: str):
        self.olt = olt
        self.pon_port = pon_port
        self.ont_id = ont_id
        self.region = region
        self.base_rx = random.uniform(-24.0, -14.0)
        self.base_tx = random.uniform(1.5, 3.5)
        self.base_temperature = random.uniform(38.0, 52.0)
        self.started_at = time.time() - random.uniform(3_600, 2_592_000)
        self.errored_seconds = 0

    def read(self) -> OntReading:
        if random.random() < 0.02:
            self.errored_seconds += random.randint(1, 3)

        return OntReading(
            olt=self.olt,
            pon_port=self.pon_port,
            ont_id=self.ont_id,
            region=self.region,
            online=True,
            rx_power_dbm=round(random.gauss(self.base_rx, 0.1), 2),
            tx_power_dbm=round(random.gauss(self.base_tx, 0.05), 2),
            temperature_celsius=round(random.gauss(self.base_temperature, 0.5), 1),
            uptime_seconds=round(time.time() - self.started_at),
            errored_seconds_total=self.errored_seconds,
        )


class SimulatedDataSource(DataSource):
    """Simulates every ONT behind a small group of OLTs."""

    def __init__(self, ports_per_olt: int = 4, onts_per_port: int = 8):
        self.onts = [
            SimulatedOnt(olt, f"1/1/{port}", f"ont-{number:03d}", region)
            for olt, region in OLT_REGIONS.items()
            for port in range(1, ports_per_olt + 1)
            for number in range(1, onts_per_port + 1)
        ]

    def read(self) -> list[OntReading]:
        return [ont.read() for ont in self.onts]


if __name__ == "__main__":
    source = SimulatedDataSource()
    print("ONT count:", len(source.read()))
    for _ in range(3):
        print(source.read()[0])
        time.sleep(1)