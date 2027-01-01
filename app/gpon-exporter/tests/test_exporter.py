from prometheus_client import CollectorRegistry

from datasource import DataSource, OntReading
from exporter import GponCollector
from simulator import OVERLOADED_PORT, OVERLOADED_PORT_ONTS, SimulatedDataSource

ONLINE = {"olt": "olt-01", "pon_port": "1/1/1", "ont_id": "ont-001", "region": "north"}
OFFLINE = {"olt": "olt-01", "pon_port": "1/1/1", "ont_id": "ont-002", "region": "north"}


class FakeSource(DataSource):
    """Two ONTs on one port: the first is online, the second is offline."""

    def read(self) -> list[OntReading]:
        return [
            OntReading(
                **ONLINE,
                online=True,
                rx_power_dbm=-20.0,
                tx_power_dbm=2.0,
                temperature_celsius=45.0,
                uptime_seconds=3600,
                errored_seconds_total=5,
            ),
            OntReading(
                **OFFLINE,
                online=False,
                rx_power_dbm=None,
                tx_power_dbm=None,
                temperature_celsius=None,
                uptime_seconds=0,
                errored_seconds_total=7,
            ),
        ]


def sample(name: str, labels: dict[str, str]) -> float | None:
    registry = CollectorRegistry()
    registry.register(GponCollector(FakeSource()))
    return registry.get_sample_value(name, labels)


def test_online_ont_reports_optical_power():
    assert sample("gpon_ont_rx_power_dbm", ONLINE) == -20.0


def test_offline_ont_has_no_optical_power_series():
    metrics = {m.name: m for m in GponCollector(FakeSource()).collect()}
    ont_ids = [s.labels["ont_id"] for s in metrics["gpon_ont_rx_power_dbm"].samples]
    assert ont_ids == ["ont-001"]


def test_offline_ont_has_status_zero():
    assert sample("gpon_ont_status", OFFLINE) == 0


def test_offline_ont_still_counts_towards_the_port():
    port = {"olt": "olt-01", "pon_port": "1/1/1", "region": "north"}
    assert sample("gpon_pon_port_ont_count", port) == 2


def test_simulator_has_the_expected_faults():
    readings = SimulatedDataSource().read()
    on_overloaded_port = [r for r in readings if (r.olt, r.pon_port) == OVERLOADED_PORT]

    assert len(on_overloaded_port) == OVERLOADED_PORT_ONTS
    assert sum(not r.online for r in readings) == 1