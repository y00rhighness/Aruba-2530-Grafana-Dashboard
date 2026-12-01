# Aruba 2530 Grafana Dashboard

A reusable Grafana dashboard for monitoring an Aruba 2530 24-port switch through Prometheus and `snmp_exporter`.

It includes:

- Status tiles for copper ports 1–24 and SFP interfaces 25–28, arranged in switch-faceplate order for copper ports.
- Summary values for switch name, firmware version, SNMP scrape status, and uptime.
- Per-port throughput graphs and aggregate throughput, error-rate, and discard-rate panels.
- Dashboard controls that discover the Prometheus SNMP `job` and switch `instance` from `ifOperStatus` metrics.
- An import-time Prometheus data-source selection, so the JSON does not depend on a particular Grafana data-source UID.

## Quick start

1. Make sure your Prometheus server scrapes the switch through an SNMP exporter and exposes the metrics/labels described in [`docs/PROMETHEUS_PREREQUISITES.md`](docs/PROMETHEUS_PREREQUISITES.md).
2. Import [`dashboards/aruba-2530-switch.json`](dashboards/aruba-2530-switch.json) into Grafana using [`docs/GRAFANA_IMPORT.md`](docs/GRAFANA_IMPORT.md).
3. In the dashboard's **SNMP job** and **Switch instance** controls, select the target switch.
4. Confirm the panels return data for the selected target. A physically unused SFP port can correctly show as down.

## Requirements

- Grafana 10 or later is recommended. The dashboard uses Grafana's built-in **Stat** and **Time series** panels and Classic dashboard JSON.
- A Grafana Prometheus data source connected to a Prometheus server with the required SNMP metrics.
- A Prometheus `snmp_exporter` job whose target produces `ifOperStatus` and the metrics listed in [`docs/PROMETHEUS_PREREQUISITES.md`](docs/PROMETHEUS_PREREQUISITES.md).
- The exporter must use a read-only SNMP identity. Keep community/auth values in a protected exporter configuration; never commit them here or use an unrestricted default community.

This repository contains the dashboard and implementation guidance. It does **not** install/configure Grafana, Prometheus, `snmp_exporter`, or the switch.

## Files

- `dashboards/aruba-2530-switch.json` — importable, target-independent dashboard.
- `docs/GRAFANA_IMPORT.md` — UI import and first-run verification steps.
- `docs/PROMETHEUS_PREREQUISITES.md` — metric, label, and exporter requirements.
- `examples/prometheus-snmp-job.yml` — secret-free scrape-job example.
- `scripts/validate_dashboard.py` — structural and portability checks.
- `CONTRIBUTING.md` — contribution and validation workflow.

## Attribution and access

This dashboard is adapted from [Grafana.com dashboard 13729, Aruba 2530 Switch, revision 1](https://grafana.com/grafana/dashboards/13729-aruba-2530-switch/). This repository adds an English layout, 24 copper and four SFP status tiles, per-port and aggregate traffic/error/discard panels, and portable data-source/target selection. Check the upstream listing's terms before redistributing the derivative outside your authorized group. No separate license grant is made by this repository.

The Gitea repository is private by default. To let others use it, grant them repository access in Gitea; importing the exported JSON does not require a Gitea account once they have obtained the file.

## Validate locally

From the repository root:

```sh
python3 scripts/validate_dashboard.py
```

See [`docs/WORKLOG.md`](docs/WORKLOG.md) for the development history.
