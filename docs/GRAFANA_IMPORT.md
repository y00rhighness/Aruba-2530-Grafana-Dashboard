# Import the dashboard into Grafana

This procedure imports the JSON as a dashboard in Grafana. It does not configure SNMP, Prometheus, or `snmp_exporter`; complete the [Prometheus prerequisites](PROMETHEUS_PREREQUISITES.md) first.

## Prerequisites

- A Grafana 10+ instance (self-managed or Grafana Cloud) with permission to create dashboards.
- A working Prometheus data source in Grafana that can query the SNMP metrics for the switch.
- At least one Prometheus `ifOperStatus` series with `job` and `instance` labels.

## Import using the Grafana UI

1. Obtain this repository (clone it if you have access, or download the dashboard JSON from Gitea).
2. In Grafana, open **Dashboards** → **New** → **Import dashboard**.
3. Upload `dashboards/aruba-2530-switch.json`.
4. In the import form, choose the Prometheus data source that scrapes the Aruba switch. The JSON declares a `DS_PROMETHEUS` input specifically so the local data-source UID does not need to match the author's.
5. Optionally change the dashboard title, folder, or UID. Keep the UID unique in your Grafana organization. If Grafana warns that an existing dashboard will be overwritten, stop and verify that is the intended target before confirming.
6. Click **Import**.
7. Use the **SNMP job** control to select a job that exposes `ifOperStatus`, then select the switch under **Switch instance**.
8. Choose a useful time range (for example, **Last 1 hour**) and verify that the summary values and port tiles populate. Open a time-series panel to verify traffic data.

Grafana's official workflow is documented at [Import dashboards](https://grafana.com/docs/grafana/latest/visualizations/dashboards/build-dashboards/import-dashboards/).

## Verify the result

- The **SNMP status** panel should be `UP` when Prometheus is scraping the selected target successfully.
- The **Switch name**, **Version**, and **Uptime** panels should return values when the system MIB metrics are present.
- Port tiles use `ifOperStatus`: an unplugged port is expected to show down; it is not by itself an exporter failure.
- Traffic, error, and discard graphs need matching interface counters over the selected time range. Some Grafana/Prometheus scrape intervals may require a longer range before rate graphs have enough samples.
- Confirm the four SFP status tiles map to the correct physical ports on your exact switch model before relying on their placement.

## If import or data selection fails

### No Prometheus data source is offered

Create or repair a Prometheus data source under **Connections** → **Data sources**, test its connection, and repeat the import. Grafana's import wizard can map the dashboard's data-source reference to a data source in the local instance.

### The SNMP job list is empty

The dashboard discovers jobs from `ifOperStatus`. Confirm the Prometheus target is healthy and the metric exists:

```promql
up
ifOperStatus
```

Check the Prometheus target's scrape error and the SNMP exporter logs. See [Prometheus prerequisites](PROMETHEUS_PREREQUISITES.md).

### The job is listed but no switch instance appears

Confirm that `ifOperStatus` has an `instance` label for that job. The exporter scrape configuration should preserve the switch address as the `instance` label, rather than leaving the exporter address as the instance.

### Some panels are empty

The selected SNMP module must expose the metrics listed in the prerequisites. Verify the metric names and labels in Prometheus before editing the dashboard. For rates, make sure the selected time range includes at least two scrapes.

### The dashboard imports but panel queries report errors

Confirm the imported Prometheus data source is selected, the target variables have values, and your Prometheus version supports the PromQL functions used. Exported JSON can be structurally valid even when the environment lacks the expected metrics.
