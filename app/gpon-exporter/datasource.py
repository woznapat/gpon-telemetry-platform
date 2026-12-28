"""Data source contract for the GPON exporter."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class OntReading:
    """State of a single ONT at one point in time."""

    olt: str
    pon_port: str
    ont_id: str
    region: str
    online: bool
    # None when the ONT is offline: there is no value to report.
    rx_power_dbm: float | None
    tx_power_dbm: float | None
    temperature_celsius: float | None
    uptime_seconds: float
    errored_seconds_total: int


class DataSource(ABC):
    """Anything that can report the current state of all ONTs."""

    @abstractmethod
    def read(self) -> list[OntReading]:
        """Return one reading per ONT."""