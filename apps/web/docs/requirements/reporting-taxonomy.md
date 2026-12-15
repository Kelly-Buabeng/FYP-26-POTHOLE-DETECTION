# Reporting taxonomy

Roadwatch Ghana must support comprehensive infrastructure reporting across structural assets, road safety infrastructure, accessibility and mobility, environmental and operational hazards, and temporary or exceptional issues. This taxonomy records approved, planned frontend behavior from Batch 01. See the [requirements register](README.md) for provenance and status and the [incident lifecycle](../workflows/incident-lifecycle.md) for what happens after submission.

## Group A — Structural infrastructure

### RW01 — Road surface defects

- Potholes.
- Cracks.
- Rutting.
- Depressions.
- Uneven pavement.
- Loose aggregates.
- Failed patches.
- Damaged slabs.
- Slippery pavement.

### RW02 — Unpaved and gravel road deterioration

- Ruts.
- Corrugation.
- Excessive dust.
- Loose gravel.
- Mud.
- Washouts.
- Erosion.
- Exposed rocks.
- Impassable roads.

### RW03 — Road shoulders and edges

- Collapsed road edges.
- Erosion.
- Edge drop-offs.
- Damaged kerbs.
- Unstable shoulders.

### RW04 — Drainage infrastructure

- Blocked gutters.
- Collapsed drains.
- Culvert defects.
- Silt accumulation.
- Missing drain or manhole covers.
- Catch basin defects.
- Drainage overflow.

### RW05 — Flooding and water-related hazards

- Flooded roads.
- Standing water.
- Submerged road sections.
- Pipe leaks affecting roads.
- Recurring water accumulation.

### RW06 — Bridges and structural assets

- Visible cracks.
- Bridge deck defects.
- Damaged railings.
- Expansion joint defects.
- Exposed reinforcement.
- Retaining wall defects.
- Suspected structural instability.

## Group B — Road safety infrastructure

### RW07 — Traffic signals

- Complete signal outage.
- Stuck signals.
- Conflicting signals.
- Abnormal flashing.
- Damaged signal poles.
- Pedestrian signal faults.
- Signal timing concerns.

### RW08 — Road signs and directional information

- Missing signs.
- Damaged signs.
- Faded signs.
- Obscured signs.
- Misleading signs.

### RW09 — Road markings and delineation

- Lane marking defects.
- Pedestrian crossing markings.
- Stop line defects.
- Directional arrow defects.
- Road stud defects.
- School-zone marking defects.

### RW10 — Street lighting and electrical infrastructure

- Streetlight outages.
- Flickering lights.
- Damaged lighting poles.
- Exposed electrical cables.
- Damaged electrical cabinets.
- Inadequate lighting.

### RW11 — Speed control infrastructure

- Damaged speed bumps.
- Unmarked speed bumps.
- Excessive speed bump dimensions.
- Suspected unauthorized speed bumps.
- Rumble strip defects.

### RW12 — Roadside safety barriers

- Guardrail defects.
- Median barrier defects.
- Damaged bollards.
- Crash cushion defects.
- Reflector defects.
- Roadside fencing defects.

## Group C — Accessibility and mobility

### RW13 — Pedestrian infrastructure

- Damaged sidewalks.
- Footbridge defects.
- Unsafe pedestrian crossings.
- Refuge island defects.
- School pedestrian facility defects.

### RW14 — Accessibility infrastructure

- Ramp defects.
- Tactile paving defects.
- Inaccessible pedestrian routes.
- Accessible signal defects.

### RW15 — Public transport and cycling infrastructure

- Bus stop defects.
- Shelter defects.
- Bus bay defects.
- Lay-by defects.
- Cycle lane defects.

## Group D — Environmental and operational hazards

### RW16 — Physical road obstructions

- Fallen trees.
- Fallen poles.
- Obstructing cargo.
- Rocks.
- Debris.
- Waste.
- Obstructing vegetation.

### RW17 — Geological and environmental hazards

- Landslides.
- Sinkholes.
- Subsidence.
- Rockfalls.
- Erosion.
- Storm damage.

### RW18 — Roadworks and construction defects

- Unsafe excavations.
- Incomplete roadworks.
- Inadequate construction warnings.
- Unsafe diversions.
- Defective repairs.
- Utility trench defects.

### RW19 — Road encroachment and obstruction of public space

- Suspected unauthorized structures.
- Occupied traffic lanes.
- Blocked footpaths.
- Obstructions affecting road visibility.

## Group E — Temporary and exceptional issues

### RW20 — Temporary traffic incidents

- Vehicle breakdowns.
- Traffic accidents.
- Vehicle or roadside fires.
- Spills.
- Animals obstructing roads.
- Temporary traffic blockages.

### RW21 — Road design and recurring safety concerns

- Dangerous bends.
- Poor junction visibility.
- Recurring accidents.
- Unsafe merging arrangements.
- Recurring bottlenecks.

### RW22 — Unclassified infrastructure issues

- Genuinely unlisted infrastructure defects.

Require a description for RW22 and send the report for moderation review so it can be reclassified where appropriate. Reserve RW22 for issues outside the other 21 categories.

## Taxonomy behavior

- Make the taxonomy searchable, versioned and configurable. Support authorized administration and extension, with consistent category use across reporting, moderation, routing and analytics.
- Preserve stable category identifiers and historical assignments when the taxonomy changes.
- Use progressive disclosure and language citizens can understand without engineering knowledge.
- Record citizen observations separately from verified engineering assessments. Observations such as suspected unauthorized structures or suspected structural instability require appropriate review before any determination of legal or structural status.
- The listed examples describe approved coverage. Approval of subtype identifiers remains open.

## Reporting fields and recovery

| Area | Fields and behavior |
| --- | --- |
| Issue | Category and subtype, observed date and time, and recurrence information. Ask for traffic impact and obstruction information where relevant. |
| Location | Adjustable geographic location using GPS capture or manual entry, road name, region and district where reliably derived, and an optional landmark. Support GPS denial, inaccurate readings and manual correction. |
| Evidence | Category-dependent photographic evidence and description, with optional additional photos and voice evidence. RW22 requires a description. Other exact mandatory evidence rules by category remain open. |
| System-managed data | Report reference, reporter association, submission timestamp, verification state, AI assessment, duplicate association, routing state, incident association and status history. Protect reporter identity. |

Support upload failure, draft recovery and offline queues. Show locally queued reports as queued until the service accepts them. Successful submission requires service acceptance.

## Safety and implementation boundaries

Keep the reporting flow safe for people who are stopped and in a safe place. The interface must never encourage reporting while driving, entering dangerous roads or taking unsafe photographs. Provide emergency guidance where appropriate and verify emergency contact numbers before release. Roadwatch Ghana has no emergency dispatch role. An unavailable AI assessment alone must never delay a critical hazard.

Use realistic, stateful mock services during frontend implementation. Real authorization, routing, AI inference, duplicate detection, evidence anonymization and maintenance services remain integration dependencies. Local validation, draft storage, photo compression and accessibility preferences may be implemented where appropriate. Frontend simulations represent workflow behavior only. Production security and institutional services require real integration.
