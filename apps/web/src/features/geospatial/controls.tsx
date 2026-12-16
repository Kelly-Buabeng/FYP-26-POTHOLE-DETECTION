"use client";
import type { ReactNode } from "react";
import { Layers, Minus, Plus } from "lucide-react";
import { Button, Choice, IconButton } from "@/components/ui/controls";
import { Popout, Panel } from "@/components/ui/overlays";
import { CategoryIcon } from "@/features/reporting/category-icon";
import type { CategoryId } from "@/features/reporting/taxonomy";
import type { Incident } from "@/features/incidents/models";
export function MapTools({
  onZoom,
  layers,
}: {
  onZoom: (delta: 1 | -1) => void;
  layers: { label: string; visible: boolean; toggle: () => void }[];
}) {
  return (
    <div className="rw-map-tools">
      <Popout
        label="Map layers"
        trigger={
          <Button variant="outline">
            <Layers size={17} />
            Layers
          </Button>
        }
      >
        {layers.map((l) => (
          <Choice key={l.label} label={l.label} checked={l.visible} onChange={l.toggle} />
        ))}
      </Popout>
      <div>
        <IconButton label="Zoom in" onClick={() => onZoom(1)}>
          <Plus size={18} />
        </IconButton>
        <IconButton label="Zoom out" onClick={() => onZoom(-1)}>
          <Minus size={18} />
        </IconButton>
      </div>
    </div>
  );
}
type Mark =
  | { category: CategoryId; severity: Incident["severity"]; uncertain: boolean; count?: never }
  | { count: number; category?: never; severity?: never; uncertain?: never };
export function Marker({
  label,
  mark,
  selected,
  onSelect,
}: {
  label: string;
  mark: Mark;
  selected: boolean;
  onSelect: () => void;
}) {
  return (
    <button
      type="button"
      aria-label={
        label +
        (mark.count !== undefined
          ? ", " + mark.count + " incidents"
          : ", " +
            (mark.severity ?? "Unknown severity") +
            (mark.uncertain ? ", approximate location" : ""))
      }
      onClick={onSelect}
      aria-pressed={selected}
      className="rw-marker"
      data-uncertain={mark.uncertain}
    >
      <span
        style={{
          background: mark.severity
            ? "var(--" + mark.severity.toLowerCase() + ")"
            : "var(--action)",
        }}
      >
        {mark.count !== undefined ? mark.count : <CategoryIcon id={mark.category} size={20} />}
      </span>
    </button>
  );
}
export function MapLayout({
  children,
  controls,
  list,
  legend,
  attribution,
}: {
  children: ReactNode;
  controls: ReactNode;
  list: ReactNode;
  legend: ReactNode;
  attribution: ReactNode;
}) {
  return (
    <div className="rw-geography">
      <section aria-label="Locations" className="rw-locations">
        {list}
      </section>
      <section className="rw-map" aria-label="Map">
        {children}
        {controls}
        <div className="rw-map-key">{legend}</div>
        <small className="rw-credit">{attribution}</small>
      </section>
      <div className="rw-location-sheet">
        <Panel
          kind="sheet"
          title="Locations"
          description="Select a record to highlight it on the map."
          trigger={<Button variant="outline">View location list</Button>}
        >
          {list}
        </Panel>
      </div>
    </div>
  );
}
