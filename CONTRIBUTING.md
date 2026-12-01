# Contributing

Thanks for helping improve the Aruba 2530 Grafana dashboard.

## Before changing the dashboard

1. Read the [README](README.md), [Grafana import guide](docs/GRAFANA_IMPORT.md), and [Prometheus prerequisites](docs/PROMETHEUS_PREREQUISITES.md).
2. Keep the exported JSON portable: use the `DS_PROMETHEUS` import input and `$job` / `$instance` variables rather than a personal data-source UID or a fixed LAN target.
3. Do not commit SNMP community strings, passwords, tokens, private auth files, or personal lab exports.
4. For a different 2530 hardware variant, verify its interface labels before changing the copper/SFP mapping. `ifName` values 25–28 were verified on one 24-port switch; do not assume they apply to every Aruba model.

## Validate a change

Run from the repository root:

```sh
python3 scripts/validate_dashboard.py
python3 -m py_compile scripts/validate_dashboard.py
git diff --check
```

If you have a Grafana test instance, import the candidate JSON and verify the selected job/instance, representative up/down ports, and traffic panels. State whether this was a structural JSON check or an actual Grafana render; they are not equivalent.

## Submit

- Keep changes focused and explain the expected behavior in the pull request or Gitea review.
- Update documentation when prerequisites, query behavior, or import steps change.
- Append a dated summary to `docs/WORKLOG.md` for meaningful changes.
- Do not claim the dashboard was tested against live hardware unless that test was actually performed.
