# gpon-telemetry-platform

[![CI](https://github.com/woznapat/gpon-telemetry-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/woznapat/gpon-telemetry-platform/actions/workflows/ci.yml)

🇵🇱 [Wersja polska](README.pl.md)

I maintained a GPON access network: a few dozen OLTs and over ten thousand
subscribers. I watched device telemetry through the vendor's own platform.
I wanted to know how a platform like that is built from scratch, so I am
building one here.

![Grafana dashboard: one ONT slowly loses optical power](docs/images/grafana-dashboard.png)

*The blue line is an ONT losing optical power. The alert fires while the
subscriber is still online.*

> **Telemetry is synthetic.** It comes from a pluggable data source that models
> typical GPON behaviour: optical degradation, subscriber outages and errors
> that rise as the signal drops. In production the same exporter would poll the
> OLTs over SNMP.

## The problem

An ONT in a subscriber's flat can lose optical power for weeks before anyone
notices. The ticket arrives only once the link is already down, even though
the data that would have predicted it was sitting on the devices all along,
scattered, with nothing pulling it together.

This project pulls it together.

## How it works

```mermaid
flowchart LR
    subgraph exporter["gpon-exporter (Python)"]
        source["Data source<br/>simulator today, SNMP later"] --> metrics["/metrics"]
    end
    prometheus["Prometheus"] -- "scrapes every 15 s" --> metrics
    prometheus -- "firing alerts" --> alertmanager["Alertmanager"]
    grafana["Grafana"] -- "queries" --> prometheus
```

The data source is pluggable. Today it simulates 126 ONTs on two OLTs. In
production it would poll the OLT over SNMP, and the rest of the exporter would
stay the same.

## Quick start

You need Docker with Compose.

```bash
git clone https://github.com/woznapat/gpon-telemetry-platform.git
cd gpon-telemetry-platform
docker compose up -d
```

| Service | Address | Notes |
| --- | --- | --- |
| Grafana | http://localhost:3000 | `admin` / `admin`, dashboard **GPON Overview** |
| Prometheus | http://localhost:9090 | alerts under `/alerts` |
| Alertmanager | http://localhost:9093 | grouped alerts |
| Exporter | http://localhost:8000/metrics | raw metrics |

The simulator has three built-in faults, so the first three alerts fire within about
12 minutes. Clean up with `docker compose down -v`.

## Alerts

| Alert | Condition | Why |
| --- | --- | --- |
| `OntOpticalPowerLow` | below -27 dBm for 5 min | A dirty connector or a bent fiber. It comes before the outage: the subscriber is still online. |
| `OntDown` | offline for 10 min | Shorter breaks are usually a customer power cycle. Waiting avoids alert fatigue. |
| `PonPortOverloaded` | more than 64 ONTs | 1:64 is the common design split ratio. More ONTs means less bandwidth for each one. |
| `ExporterDown` | no telemetry for 2 min | Without data the other alerts go quiet and the network looks healthy. |

![Three network alerts firing in Prometheus](docs/images/prometheus-alerts.png)

I tested `ExporterDown` by stopping the exporter on the cluster. The other
three alerts went inactive, although the simulated faults were still there:

![ExporterDown firing while the other alerts are inactive](docs/images/exporter-down-firing.png)

## Running on Azure

The same exporter, alerts and dashboard also run on AKS. Terraform creates the
network, the container registry and the cluster. Helm installs the application.

```mermaid
flowchart LR
    push["Push to main"] --> checks["Tests, Helm lint,<br/>Terraform validate"]
    checks --> login["Azure login<br/>with OIDC"]
    login --> image["Build and push<br/>image to ACR"]
    image --> deploy["Helm upgrade<br/>on AKS"]
```

- **No stored passwords.** GitHub Actions logs in with a short-lived token.
  Azure accepts it only from the main branch of this repository.
- **Every image is tagged with its commit SHA**, so it is always clear which
  code is running.
- **A failed deployment rolls back** to the previous version.
- **Pull requests only run the checks.** They never deploy.

![Exporter and monitoring pods on AKS](docs/images/aks-pods.png)

![The dashboard served from AKS](docs/images/aks-dashboard.png)

## Design decisions

- **An offline ONT reports no optical power instead of 0.** 0 dBm is a real and
  very strong signal, so a dead ONT would look healthy.
- **Dashboards and alerts are code.** Delete every container and volume, start
  again, and everything comes back without a single click.
- **Image versions are pinned.** Everyone who clones the repository gets the
  same stack.
- **Faults are fixed, not random.** Every demo triggers the same alerts.

## Known limitations

- The data is simulated, and the degradation is much faster than in a real
  network.
- Alertmanager groups alerts but does not send them anywhere yet.

## Repository layout

| Path | Content |
| --- | --- |
| `app/gpon-exporter/` | Python exporter and simulator |
| `observability/` | Prometheus, Alertmanager and Grafana configuration |
| `infra/` | Terraform for Azure |
| `charts/gpon-exporter/` | Helm chart |
| `.github/workflows/` | tests and deployment |
| `docker-compose.yml` | the local stack |

## Status

- [x] Exporter with a pluggable data source
- [x] Prometheus, Alertmanager and Grafana in Docker Compose
- [x] Alert rules and dashboard as code
- [x] Azure network in Terraform
- [x] AKS cluster, container registry and remote state
- [x] Helm deployment
- [x] Automated tests
- [x] CI/CD with GitHub Actions and OIDC
