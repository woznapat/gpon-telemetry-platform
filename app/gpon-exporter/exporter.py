"""Prometheus exporter for GPON ONT telemetry."""

import signal
import threading
from collections import Counter

from prometheus_client import start_http_server
from prometheus_client.core import REGISTRY, CounterMetricFamily, GaugeMetricFamily

from datasource import DataSource
from simulator import SimulatedDataSource

PORT = 8000
ONT_LABELS = ["olt", "pon_port", "ont_id", "region"]
PORT_LABELS = ["olt", "pon_port", "region"]


class GponCollector:
    """Reads the data source on every scrape and converts it to metrics."""

    def __init__(self, source: DataSource):
        self.source = source

    def collect(self):
        rx_power = GaugeMetricFamily(
            "gpon_ont_rx_power_dbm", "Optical power received by the ONT", labels=ONT_LABELS
        )
        tx_power = GaugeMetricFamily(
            "gpon_ont_tx_power_dbm", "Optical power transmitted by the ONT", labels=ONT_LABELS
        )
        temperature = GaugeMetricFamily(
            "gpon_ont_temperature_celsius", "ONT temperature", labels=ONT_LABELS
        )
        status = GaugeMetricFamily(
            "gpon_ont_status", "ONT status: 1 = online, 0 = offline", labels=ONT_LABELS
        )
        uptime = GaugeMetricFamily(
            "gpon_ont_uptime_seconds", "Time since the last ONT restart", labels=ONT_LABELS
        )
        errored_seconds = CounterMetricFamily(
            "gpon_ont_errored_seconds", "Seconds with transmission errors", labels=ONT_LABELS
        )
        ont_count = GaugeMetricFamily(
            "gpon_pon_port_ont_count", "Number of ONTs on the PON port", labels=PORT_LABELS
        )

        onts_per_port = Counter()

        for ont in self.source.read():
            labels = [ont.olt, ont.pon_port, ont.ont_id, ont.region]
            onts_per_port[(ont.olt, ont.pon_port, ont.region)] += 1

            status.add_metric(labels, int(ont.online))
            uptime.add_metric(labels, ont.uptime_seconds)
            errored_seconds.add_metric(labels, ont.errored_seconds_total)

            # An offline ONT reports no optics, so the series is left out.
            if ont.rx_power_dbm is not None:
                rx_power.add_metric(labels, ont.rx_power_dbm)
            if ont.tx_power_dbm is not None:
                tx_power.add_metric(labels, ont.tx_power_dbm)
            if ont.temperature_celsius is not None:
                temperature.add_metric(labels, ont.temperature_celsius)

        for port_labels, count in onts_per_port.items():
            ont_count.add_metric(list(port_labels), count)

        yield from (
            rx_power, tx_power, temperature, status, uptime, errored_seconds, ont_count
        )


if __name__ == "__main__":
    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda signum, frame: stop.set())
    signal.signal(signal.SIGINT, lambda signum, frame: stop.set())

    REGISTRY.register(GponCollector(SimulatedDataSource()))
    start_http_server(PORT)
    print(f"Exporter listening on http://localhost:{PORT}/metrics")

    stop.wait()
    print("Exporter stopped")