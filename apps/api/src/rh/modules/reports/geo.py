"""Geographic validation for reports.

TODO(Sprint 2): replace the bounding box with the national boundary polygon (e.g. a
``geo_boundaries`` table loaded from Ghana Statistical Service / OSM admin-level-2
shapes and checked with ``ST_Covers``). The box below also accepts points just across
the borders with Cote d'Ivoire, Burkina Faso and Togo, and in the Gulf of Guinea. The
same boundary data will later fill ``reports.region`` / ``reports.district``.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BoundingBox:
    min_lat: float
    max_lat: float
    min_lng: float
    max_lng: float

    def contains(self, latitude: float, longitude: float) -> bool:
        return (
            self.min_lat <= latitude <= self.max_lat and self.min_lng <= longitude <= self.max_lng
        )


#: Generous box around Ghana (approx. lat 4.7..11.2, lng -3.3..1.2) with a small margin.
GHANA_BBOX = BoundingBox(min_lat=4.5, max_lat=11.5, min_lng=-3.5, max_lng=1.5)


def is_within_ghana(latitude: float, longitude: float) -> bool:
    """True if the point is (approximately) inside Ghana. See the module TODO."""
    return GHANA_BBOX.contains(latitude, longitude)


#: Largest accepted bbox side in degrees - comfortably all of Ghana (about 3.9 x 6.6),
#: so a map query can never ask for a continent.
MAX_BBOX_SPAN_DEGREES = 10.0


def parse_bbox(value: str) -> BoundingBox:
    """Parse ``min_lng,min_lat,max_lng,max_lat`` (the GeoJSON/OGC order).

    Raises ``ValueError`` with a human-readable message when the box is malformed.
    """
    parts = [part.strip() for part in value.split(",")]
    if len(parts) != 4:
        raise ValueError("bbox must be 'min_lng,min_lat,max_lng,max_lat'")
    try:
        min_lng, min_lat, max_lng, max_lat = (float(part) for part in parts)
    except ValueError as exc:
        raise ValueError("bbox values must be numbers") from exc
    if not all(-180 <= lng <= 180 for lng in (min_lng, max_lng)):
        raise ValueError("bbox longitudes must be between -180 and 180")
    if not all(-90 <= lat <= 90 for lat in (min_lat, max_lat)):
        raise ValueError("bbox latitudes must be between -90 and 90")
    if min_lng >= max_lng or min_lat >= max_lat:
        raise ValueError("bbox minimums must be smaller than maximums")
    if max_lng - min_lng > MAX_BBOX_SPAN_DEGREES or max_lat - min_lat > MAX_BBOX_SPAN_DEGREES:
        raise ValueError(f"bbox sides may be at most {MAX_BBOX_SPAN_DEGREES:g} degrees")
    return BoundingBox(min_lat=min_lat, max_lat=max_lat, min_lng=min_lng, max_lng=max_lng)
