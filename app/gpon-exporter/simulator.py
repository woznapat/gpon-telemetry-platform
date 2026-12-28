"""Simulated GPON data source: realistic readings without real hardware."""

import random
import time

from datasource import DataSource, OntReading

OLT_REGIONS = {"olt-01": "north", "olt-02": "south"}

# Faults are fixed, not random, so every run triggers the same alerts.
DEGRADING_ONT = ("olt-01", "1/1/2", "ont-003")
OFFLINE_ONT = ("olt-02", "1/1/1", "ont-005")
OVERLOADED_PORT = ("olt-02", "1/1/4")
OVERLOADED_PORT_ONTS = 70

RX_ALERT_THRESHOLD_DBM = -27.0
DEGRADATION_DB_PER_MINUTE = 0.5
DEGRADATION_FLOOR_DBM = -29.0


class SimulatedOnt:
    """One virtual ONT with its own stable baseline."""

    def __init__(self, olt: str, pon_port: str, ont_id: str, region: str):
        self.olt = olt
        self.pon_port = pon_port
        self.ont_id = ont_id
        self.region = region
        self.online = (olt, pon_port, ont_id) != OFFLINE_ONT
        self.degrading = (olt, pon_port, ont_id) == DEGRADING_ONT
        self.base_rx = -24.0 if self.degrading else random.uniform(-24.0, -14.0)
        self.base_tx = random.uniform(1.5, 3.5)
        self.base_temperature = random.uniform(38.0, 52.0)
        self.created_at = time.time()
        self.started_at = self.created_at - random.uniform(3_600, 2_592_000)
        self.errored_seconds = 0

    def current_rx(self) -> float:
        """Received power; a degrading ONT slowly loses signal."""
        level = self.base_rx
        if self.degrading:
            minutes = (time.time() - self.created_at) / 60
            level = max(level - DEGRADATION_DB_PER_MINUTE * minutes, DEGRADATION_FLOOR_DBM)
        return round(random.gauss(level, 0.1), 2)

    def read(self) -> OntReading:
        if not self.online:
            return OntReading(
                olt=self.olt,
                pon_port=self.pon_port,
                ont_id=self.ont_id,
                region=self.region,
                online=False,
                rx_power_dbm=None,
                tx_power_dbm=None,
                temperature_celsius=None,
                uptime_seconds=0,
                errored_seconds_total=self.errored_seconds,
            )

        rx_power = self.current_rx()
        error_chance = 0.5 if rx_power < RX_ALERT_THRESHOLD_DBM else 0.02
        if random.random() < error_chance:
            self.errored_seconds += random.randint(1, 3)

        return OntReading(
            olt=self.olt,
            pon_port=self.pon_port,
            ont_id=self.ont_id,
            region=self.region,
            online=True,
            rx_power_dbm=rx_power,
            tx_power_dbm=round(random.gauss(self.base_tx, 0.05), 2),
            temperature_celsius=round(random.gauss(self.base_temperature, 0.5), 1),
            uptime_seconds=round(time.time() - self.started_at),
            errored_seconds_total=self.errored_seconds,
        )


class SimulatedDataSource(DataSource):
    """Simulates every ONT behind a small group of OLTs."""

    def __init__(self, ports_per_olt: int = 4, onts_per_port: int = 8):
        self.onts = []
        for olt, region in OLT_REGIONS.items():
            for port in range(1, ports_per_olt + 1):
                pon_port = f"1/1/{port}"
                overloaded = (olt, pon_port) == OVERLOADED_PORT
                ont_total = OVERLOADED_PORT_ONTS if overloaded else onts_per_port
                for number in range(1, ont_total + 1):
                    self.onts.append(
                        SimulatedOnt(olt, pon_port, f"ont-{number:03d}", region)
                    )

    def read(self) -> list[OntReading]:
        return [ont.read() for ont in self.onts]


if __name__ == "__main__":
    readings = SimulatedDataSource().read()
    print("ONT count:", len(readings))
    print("Offline:", [r.ont_id for r in readings if not r.online])