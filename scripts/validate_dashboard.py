#!/usr/bin/env python3
"""Validate portability and layout invariants of the Aruba 2530 dashboard."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
DASHBOARD_PATH = ROOT / "dashboards" / "aruba-2530-switch.json"
EXPECTED_DATASOURCE = "${DS_PROMETHEUS}"


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def walk(value: Any):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def main() -> int:
    try:
        dashboard = json.loads(DASHBOARD_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"cannot read dashboard JSON: {exc}")

    if dashboard.get("title") != "Aruba 2530 Switch":
        fail("unexpected or missing dashboard title")
    if dashboard.get("uid") != "aruba-2530-switch":
        fail("dashboard UID is missing or unexpected")

    inputs = dashboard.get("__inputs", [])
    if not any(
        item.get("name") == "DS_PROMETHEUS"
        and item.get("type") == "datasource"
        and item.get("pluginId") == "prometheus"
        for item in inputs
    ):
        fail("Grafana import-time Prometheus data-source input is missing")

    variables = {item.get("name"): item for item in dashboard.get("templating", {}).get("list", [])}
    for name in ("job", "instance"):
        item = variables.get(name)
        if not item or item.get("type") != "query":
            fail(f"query variable {name!r} is missing")
        if item.get("datasource", {}).get("uid") != EXPECTED_DATASOURCE:
            fail(f"query variable {name!r} is not mapped to the Prometheus import input")

    panels = dashboard.get("panels")
    if not isinstance(panels, list) or not panels:
        fail("dashboard has no top-level panels")
    ids = [panel.get("id") for panel in panels]
    if None in ids or len(ids) != len(set(ids)):
        fail("panel IDs must exist and be unique")

    rectangles: list[tuple[int, tuple[int, int, int, int]]] = []
    for panel in panels:
        panel_id = panel["id"]
        grid = panel.get("gridPos")
        if not isinstance(grid, dict):
            fail(f"panel {panel_id} has no gridPos")
        try:
            x, y, width, height = (grid[key] for key in ("x", "y", "w", "h"))
        except KeyError as exc:
            fail(f"panel {panel_id} is missing gridPos field {exc}")
        if not all(isinstance(value, int) for value in (x, y, width, height)):
            fail(f"panel {panel_id} gridPos values must be integers")
        if x < 0 or y < 0 or width < 1 or height < 1 or x + width > 24:
            fail(f"panel {panel_id} is outside the 24-column dashboard grid: {grid}")
        rect = (x, x + width, y, y + height)
        for other_id, other in rectangles:
            overlap = rect[0] < other[1] and other[0] < rect[1] and rect[2] < other[3] and other[2] < rect[3]
            if overlap:
                fail(f"panels {panel_id} and {other_id} overlap")
        rectangles.append((panel_id, rect))

    status_panels: dict[int, int] = {}
    query_expressions: list[str] = []
    for panel in panels:
        for target in panel.get("targets", []):
            expr = target.get("expr", "")
            if not isinstance(expr, str):
                continue
            query_expressions.append(expr)
            match = re.search(r'\bifOperStatus\{[^}]*ifName="(\d+)"', expr)
            if match:
                port = int(match.group(1))
                if port in status_panels:
                    fail(f"duplicate ifOperStatus status query for ifName {port}")
                status_panels[port] = panel["id"]
                if 'job=~"$job"' not in expr or 'instance=~"$instance"' not in expr:
                    fail(f"status query for ifName {port} is not target-variable driven")

    expected_ports = set(range(1, 29))
    if set(status_panels) != expected_ports:
        missing = sorted(expected_ports - status_panels.keys())
        unexpected = sorted(status_panels.keys() - expected_ports)
        fail(f"physical-port status coverage mismatch; missing={missing}, unexpected={unexpected}")

    required_titles = {
        "Interface throughput",
        "Interface errors / second",
        "Interface discards / second",
    }
    titles = {panel.get("title") for panel in panels}
    missing_titles = required_titles - titles
    if missing_titles:
        fail(f"required aggregate panels are missing: {sorted(missing_titles)}")

    serialized = json.dumps(dashboard, ensure_ascii=False)
    forbidden = ("192.168.100.234", "snmp-aruba-234", "b95f4d7f-a72a-434b-b55f-22b67f23926d")
    for token in forbidden:
        if token in serialized:
            fail(f"dashboard contains a non-portable lab-specific value: {token}")

    datasource_refs = [
        item for item in walk(dashboard)
        if item.get("type") == "prometheus" and "uid" in item
    ]
    if not datasource_refs or any(item.get("uid") != EXPECTED_DATASOURCE for item in datasource_refs):
        fail("one or more Prometheus references are not mapped to DS_PROMETHEUS")
    if not query_expressions:
        fail("dashboard contains no Prometheus expressions")

    print(
        f"PASS: {len(panels)} panels; {len(status_panels)} unique physical-port status queries "
        "(ifName 1–28); Prometheus import input and job/instance variables present; "
        "dashboard is target-portable; all panels fit the 24-column grid without overlap."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
