# Prometheus and SNMP prerequisites

The dashboard is only a visualization. Configure and verify the SNMP exporter and Prometheus scrape job separately.

## Required series and labels

The dashboard uses these metrics:

- Interface state and counters: `ifOperStatus`, `ifHCInOctets`, `ifHCOutOctets`, `ifInErrors`, `ifOutErrors`, `ifInDiscards`, and `ifOutDiscards`.
- System data: `sysName`, `sysDescr`, and `sysUpTime`.
- Prometheus scrape health: `up`.

The interface and system metrics must have `job` and `instance` labels. Interface metrics also need `ifName`. The dashboard's dropdowns discover the job and target from `ifOperStatus`.

The provided port layout expects `ifName` 1–24 to identify the 24 copper ports and `ifName` 25–28 to identify the four SFPs. That mapping was confirmed on one Aruba 2530 24-port switch; verify the actual `ifName` / `ifDescr` mapping on a different SKU or exporter module before treating the tiles as physical-port truth.

## Example Prometheus scrape job

Adapt the placeholder target, exporter DNS name, auth profile, and module to your environment. Add this item under the `scrape_configs:` list in Prometheus. The example contains no SNMP credential values:

```yaml
- job_name: snmp-aruba-switch
  metrics_path: /snmp
  params:
    auth: [aruba_operator]  # Auth profile defined in the protected snmp_exporter config
    module: [if_mib]        # Must expose the metrics listed above
  static_configs:
    - targets: [192.0.2.10] # Replace with the switch management address
  relabel_configs:
    - source_labels: [__address__]
      target_label: __param_target
    - source_labels: [__param_target]
      target_label: instance
    - target_label: __address__
      replacement: snmp-exporter.internal.example:9116
```

A complete, copyable version is in [`examples/prometheus-snmp-job.yml`](../examples/prometheus-snmp-job.yml). The sample `auth` name and `module` must exist in your install's exporter configuration. Validate the Prometheus configuration with `promtool check config` before reloading it.

## SNMP security

- Use a dedicated least-privilege SNMP identity with read-only access; do not use an unrestricted manager community or the default `public` community.
- Keep SNMPv2c community values (or SNMPv3 credentials) in the protected exporter auth configuration or secret manager, not in this repository or a Prometheus job committed to Git.
- Keep the exporter private to the monitoring network. Do not publish TCP 9116 to the public Internet.
- Prefer SNMPv3 when the switch and exporter are configured for it; the dashboard itself consumes Prometheus metrics and is not tied to an SNMP protocol version.

## Validate before importing

1. Run `promtool check config <prometheus-config.yml>` after adapting the scrape job.
2. Confirm the switch target is healthy in Prometheus (`up == 1`).
3. Query `ifOperStatus` and verify `job`, `instance`, and `ifName` labels.
4. Query each required counter/system metric and confirm it has series for that same job and instance.
5. If counters are absent, update the SNMP exporter module/generator configuration before debugging Grafana panels.
