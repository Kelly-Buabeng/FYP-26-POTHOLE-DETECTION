"""The web reporting taxonomy RW01..RW22 and its mapping to the 7 mobile codes (F-05).

Titles and groups are copied from ``apps/web/src/features/reporting/taxonomy.ts`` and
``subtypes.ts``. Subtypes stay free-text labels: the web marks its subtype IDs as
unapproved, so the API stores the label the reporter chose and does not validate it.

* ``LEGACY_FOR_RW``: what each RW category is called on the mobile routes (the nearest
  of the 7 legacy top-level codes). Mobile views keep showing only legacy codes.
* ``RW_PARENT_FOR_LEGACY``: how a mobile report appears on the web routes.

Dedup radius and expiry: copied from the mapped legacy category where the meaning is
the same (pothole, flooding, obstruction, accident, traffic signal); 25-150 m
otherwise. These are working defaults, not approved policy (the web docs leave
duplicate and expiry policy open). ``requires_photo`` is false: the web makes evidence
optional.
"""

from __future__ import annotations

from dataclasses import dataclass

GROUP_A = "Group A — Structural infrastructure"
GROUP_B = "Group B — Road safety infrastructure"
GROUP_C = "Group C — Accessibility and mobility"
GROUP_D = "Group D — Environmental and operational hazards"
GROUP_E = "Group E — Temporary and exceptional issues"


@dataclass(frozen=True)
class WebCategory:
    code: str
    title: str
    group: str
    legacy_code: str
    dedup_radius_m: int | None
    expires_after_hours: int | None = None


WEB_TAXONOMY: tuple[WebCategory, ...] = (
    WebCategory("RW01", "Road surface defects", GROUP_A, "pothole", 15),
    WebCategory("RW02", "Unpaved and gravel road deterioration", GROUP_A, "pothole", 25),
    WebCategory("RW03", "Road shoulders and edges", GROUP_A, "pothole", 25),
    WebCategory("RW04", "Drainage infrastructure", GROUP_A, "infrastructure", 25),
    WebCategory("RW05", "Flooding and water-related hazards", GROUP_A, "flooding", 150, 24),
    WebCategory("RW06", "Bridges and structural assets", GROUP_A, "infrastructure", 50),
    WebCategory("RW07", "Traffic signals", GROUP_B, "traffic_signal", None),
    WebCategory("RW08", "Road signs and directional information", GROUP_B, "infrastructure", 25),
    WebCategory("RW09", "Road markings and delineation", GROUP_B, "infrastructure", 25),
    WebCategory(
        "RW10", "Street lighting and electrical infrastructure", GROUP_B, "infrastructure", 25
    ),
    WebCategory("RW11", "Speed control infrastructure", GROUP_B, "infrastructure", 25),
    WebCategory("RW12", "Roadside safety barriers", GROUP_B, "infrastructure", 25),
    WebCategory("RW13", "Pedestrian infrastructure", GROUP_C, "pedestrian", 25),
    WebCategory("RW14", "Accessibility infrastructure", GROUP_C, "pedestrian", 25),
    WebCategory(
        "RW15", "Public transport and cycling infrastructure", GROUP_C, "infrastructure", 25
    ),
    WebCategory("RW16", "Physical road obstructions", GROUP_D, "obstruction", 50, 6),
    WebCategory("RW17", "Geological and environmental hazards", GROUP_D, "obstruction", 100),
    WebCategory("RW18", "Roadworks and construction defects", GROUP_D, "infrastructure", 50),
    WebCategory(
        "RW19", "Road encroachment and obstruction of public space", GROUP_D, "obstruction", 50
    ),
    WebCategory("RW20", "Temporary traffic incidents", GROUP_E, "accident", 100, 3),
    WebCategory("RW21", "Road design and recurring safety concerns", GROUP_E, "infrastructure", 50),
    WebCategory("RW22", "Unclassified infrastructure issues", GROUP_E, "infrastructure", 25),
)
WEB_CATEGORY_CODES: tuple[str, ...] = tuple(c.code for c in WEB_TAXONOMY)

RW_PARENT_FOR_LEGACY: dict[str, str] = {
    "pothole": "RW01",
    "traffic_signal": "RW07",
    "obstruction": "RW16",
    "accident": "RW20",
    "flooding": "RW05",
    "infrastructure": "RW22",
    "pedestrian": "RW13",
}

#: RW22 is for unlisted issues: the web requires a description and so does the API.
DESCRIPTION_REQUIRED_CODES = frozenset({"RW22"})
