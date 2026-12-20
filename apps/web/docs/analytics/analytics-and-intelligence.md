# Analytics and intelligence specification

**Batch 06 — Proposed detailed definitions pending approval.** Analytics support daily operations throughout Roadwatch Ghana, alongside a dedicated intelligence centre. The [39-metric catalogue](metric-catalogue.md) is the canonical calculation draft; [interface inventory](../requirements/interface-inventory.md) and [information architecture](../architecture/information-architecture.md) locate its consumers. Backend data/model/telemetry integrations remain deferred.

## Questions and analytical capabilities

| Operational question | Contextual modules / interfaces | Metrics and analysis |
| --- | --- | --- |
| What needs attention now? | DSH, INC, GEO | MET01–MET08, MET15; volumes, unique issues, severity versus priority, backlog/age and scope-safe hotspots |
| Is participation broad and independent? | CIT, EXP, ANA21 | MET01–MET03, MET37; reports, incident confirmations and distinct contributors remain different units; no population representativeness claim |
| Are maintenance and inspections progressing? | INS, MNT, AST | MET08, MET10–MET19; inspection coverage/findings, completion, delay, preventive/corrective work, recurrence, condition and deterioration |
| Can available resources support work? | RES, MNT, ANA | MET20–MET25; workload, equipment/material use, estimated/allocated/actual GHS, cost per independently approved job and context-aware contractor outcomes |
| Are verification decisions reliable and fair? | MOD, ANA23–ANA24 | MET09, MET26–MET34; pending/decided cases, requests, appeals, privacy exceptions, evaluated model errors and human corrections |
| Are institutional and technical exceptions visible? | GOV, PLT, DSH | MET35–MET36; versioned service policy, governance scope and sanitized health/data-quality evidence |
| What might happen and what options exist? | ANA26–ANA28, ANA33 | MET38–MET39; explicitly simulated predictive deterioration/demand and prescriptive intervention scenarios until validated |

Descriptive analysis summarizes accepted observations. Diagnostic drilldown inspects authorized contributing records and possible explanations without claiming causation. Predictive analysis requires documented inputs, model/version, horizon, validation and uncertainty; until available, show reproducible simulated fixtures. Prescriptive scenarios compare feasible alternatives and assumptions; they do not authorize priority changes, assignments, spending or institutional decisions. Consequential actions require explicit human authority and current workflow conditions.

## Pothole evaluation contract

The original wording “detect at least 85% of actual potholes” is treated as a **proposed recall target**: TP/(TP+FN) >= 0.85, subject to confirmation of source and protocol. It is not 85% prediction confidence, overall accuracy or proof of a validated service. The independent original F1–F60 source was not located; do not reconstruct it from the target.

An approved protocol must specify annotation unit, eligible actual potholes, image/road/location sampling, matching rule/tolerance, prediction operating point, multiple detections, dataset split and leakage checks. Report precision TP/(TP+FP), recall TP/(TP+FN), F1 and raw FP/FN counts under the same frozen dataset/model version. Include class/road/image-condition coverage, missing labels, annotation uncertainty and evaluation date. A human correction is not automatically a verified reference label. Confidence is a model output for one prediction, not evaluated performance. Unsupported categories remain human-verifiable. Low confidence alone never rejects a report; high confidence does not establish engineering severity or operational priority. No automatic retraining is specified.

## Visualization standards and decision support

These standards apply Neuvora's visualization reference and a **manual read** of the pinned OpenAI visualization-strategy-and-critique skill (89a096c0a8e28ea159dac28ce1d2313b2045a5fa); no native specialist invocation is claimed. This is specification guidance, not finalized visual composition or generated design concepts.

- Choose the question and comparison before chart form. Bars/dots compare categories; lines compare time; histograms/box plots show distributions; tables expose precise values, definitions and exceptions. Maps are appropriate only when geography changes the decision. Avoid decorative chart galleries, equal-weight KPI grids, 3D distortion, misleading dual axes and truncated bar baselines.
- Use Apache ECharts as primary charting and MapLibre GL JS as primary mapping under the approved architecture. D3, deck.gl or other specialists need a demonstrated gap and approval; no dependencies are installed.
- Show units, denominator, period, comparison basis and sample/coverage near evidence. Distinguish stock from flow, first-cycle from reopened-cycle performance and compatible from incompatible cost/condition units. Align periods and disclose normalization, smoothing, binning or sampling. Do not invent benchmarks or use an approval rate as a reviewer ranking.
- Use restrained semantic colors with labels/shapes/patterns; ordered magnitude gets an ordered scale, categories distinct labels. Do not equate unknown with low severity or use color alone. Legends/labels and important values remain available without hover.
- Keyboard focus and touch selection expose the same essential information as pointer interaction. Each chart has an accessible name, concise textual finding/limitation and equivalent table. Charts must not trap focus. Maintain logical reading order, reduced motion and responsive readable labels; on narrow screens prioritize the main comparison and move secondary detail into accessible controls.
- Show loading, empty, no-results, partial, stale, invalid, offline and error states distinctly. Keep last permissible stale data labeled; remove protected content after revoked access. Preserve authorized filters through recoverable retries and show uncertainty intervals only when defensible. Otherwise state that uncertainty is not quantified.
- Coordinate table, map, chart and export filters using the same data/definition version and active scope. Drilldown requires record/field authorization independently of aggregate access. Include filter manifest, definition, freshness, units and limitations in exports; reauthorize generation and retrieval.
- Large datasets need service aggregation, pagination or virtualization appropriate to the question. Avoid client-side fetching of unfiltered protected data. Declare sampling/binning and preserve totals. Rendering/performance budgets are not approved; measure realistic fixtures before optimizing.

## Geospatial standards

Use authorized road, asset, incident, jurisdiction and condition layers with explicit source/version/coverage. At broad zoom, cluster or aggregate without implying exact point precision; at closer zoom, reveal eligible detail only within location/disclosure constraints. Clustering totals must use the same filters and canonical incident rules as tables. Changing zoom cannot reveal previously unauthorized data.

Distinguish reported issue density from validated condition. Use an appropriate geographic denominator/projection where density is shown. Uncertain coordinates should have uncertainty metadata/representation; manual corrections preserve source and history. Unknown positions remain in a separate count and accessible non-map list. Boundary geometry is not institutional ownership; preserve gaps/overlaps for authorized review.

Provide non-map search, lists and tables; keyboard and touch alternatives to drag-only operations; meaningful legends and zoom context; low-bandwidth and map-failure fallback. Provider/tile/geocoding selection and authoritative Ghanaian datasets remain pending. Verify attribution and licensing for every map/tile/data source before use; no paid provider is selected. Public visitors receive approved aggregates only and never a protected map, individual incident, condition exploration or detailed maintenance.

Small-group, precise-location and combined-filter inference risks require approved disclosure/generalization rules. No suppression cutoff is invented. Evidence redaction, identity filtering and scoped exports require trusted services.

## Integration and verification expectations

Use typed source contracts with event time, ingestion/update time, definition version, scope, entity IDs, missingness and provenance. Stateful mocks must be realistic and reproducible, including duplicate reporters, merged incidents, multiple work orders, missing timestamps, empty denominators, revoked access and partial data. Simulated predictions and telemetry remain clearly identified.

Future verification must independently calculate known-fixture results, check filter consistency and deduplication, compare charts/tables/exports, exercise accessible keyboard/touch behavior and inspect desktop/mobile rendering. Documentation checks here are not executed product/model/accessibility tests. See [readiness](../implementation/readiness.md) and the [decision register](../requirements/decision-register.md) for data, model, metric and policy blockers.
