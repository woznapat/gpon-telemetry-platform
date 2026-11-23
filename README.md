# gpon-telemetry-platform

🇵🇱 [Wersja polska](README.pl.md)

I maintained a GPON access network — a few dozen OLTs and over ten thousand
subscribers. I watched device telemetry through the vendor's own platform.
I wanted to know how a platform like that is built from scratch, so I am
building one here.

## The problem

An ONT in a subscriber's flat can lose optical power for weeks before anyone
notices. The ticket arrives only once the link is already down — even though
the data that would have predicted it was sitting on the devices all along,
scattered, with nothing pulling it together.

This project pulls it together.

## What it does

A simulator pretends to be a fleet of ONT devices and sends their telemetry:
transmit and receive power, forward error correction counters, uptime,
temperature. A collector takes that in, stores it as metrics and exposes
alerting rules — for example "receive power dropped below threshold on three
devices behind the same OLT port", which in a real network usually means one
damaged fibre in a splitter, not three independent faults.

## How it is built

All infrastructure comes from Terraform — network, AKS cluster, container
registry, Key Vault. The application is deployed to the cluster with Helm.
GitHub Actions builds the image, scans it and rolls it out. Prometheus
collects the metrics, Grafana draws the dashboards.

It comes up with one `terraform apply` and goes away with one
`terraform destroy`, because I pay for it myself.

## Status

- [x] repository skeleton
- [ ] network in Terraform
- [ ] AKS cluster, container registry, Key Vault
- [ ] simulator and collector
- [ ] Helm deployment
- [ ] CI/CD pipeline
- [ ] alerting rules and Grafana dashboard

## Documentation

- [Architecture](docs/architecture.md)
- [GPON glossary](docs/gpon-glossary.md) — start here if ONT and OLT mean nothing to you
- [Design decisions](docs/decisions.md) — what I chose and why
- [Runbook](docs/runbook.md) — what to do when it breaks
