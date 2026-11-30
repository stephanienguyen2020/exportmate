import { test } from "node:test";
import assert from "node:assert/strict";
import { REGISTRY, withCompanySeverity, workspaceReaders } from "../agents/tools.js";

// GET /api/v1/news-matches' `severities` (backend services/alert_severity.py).
const severity = {
  impactId: "tariff~co-1",
  level: "medium",
  reason: "Low harshness for Vietnam's HS 940360 into the US (your order's product); 1 open order it reaches ships within 90 days.",
  harshness: {
    market: "US", exporter: "VN", hs6: "940360", level: "low", score: 0.28,
    reasons: ["Imports from Vietnam are already declining"], scoredBy: "gemini", modelVersion: "gemini-3.5-flash",
  },
  ownOrderRow: true,
  ordersSoon: 1,
};

test("an alert about a scored trade measure carries the backend's severity as it comes", () => {
  const [tariff, rule] = withCompanySeverity(
    [{ id: "tariff~co-1", severity: "high", headline: "US tariff" }, { id: "rule~co-1", severity: "high", headline: "EU rule" }],
    [severity],
  );
  assert.equal(tariff.severity, "medium");
  assert.deepEqual(tariff.companySeverity, severity);
  // No score for its measure: the scan's level, unchanged.
  assert.deepEqual(rule, { id: "rule~co-1", severity: "high", headline: "EU rule" });
  // The browser demo, or severities that couldn't be read: every alert keeps the scan's level.
  assert.deepEqual(withCompanySeverity([{ id: "tariff~co-1", severity: "high" }], null), [{ id: "tariff~co-1", severity: "high" }]);
});

test("severities are read from the company backend with the caller's token, never in the demo", async () => {
  const asked = [];
  const readers = workspaceReaders(async (path) => (asked.push(path), { status: 200, body: { data: { newsAvailable: true, matches: [], severities: [severity] } } }), null);
  assert.deepEqual(await readers.newsSeverities(), [severity]);
  assert.deepEqual(asked, ["/api/v1/news-matches"]);
  assert.equal(workspaceReaders(null, { orders: [] }).newsSeverities, null);
});

test("get_alerts says its severity is read live, so its answers aren't cached", () => {
  assert.equal(REGISTRY.get_alerts.live, true);
  assert.match(REGISTRY.get_alerts.declaration.description, /the company's own severity, from how harsh the measure is/);
});
