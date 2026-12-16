"use client";
import { useId, useState } from "react";
import { Camera, MapPin, LocateFixed } from "lucide-react";
import { Button, Field, Input, Select } from "@/components/ui/controls";
import { Notice, Progress } from "@/components/ui/feedback";
import { Combobox } from "@/components/ui/combobox";
import { Details } from "@/components/patterns/details";
import { categories, type CategoryId } from "./taxonomy";
import { CategoryIcon } from "./category-icon";
import type { LocalDraft } from "@/lib/persistence/drafts";
import type { Location } from "@/features/geospatial/models";
import type { Evidence } from "./models";

const options = categories.map(({ id, title }) => ({ id, label: title }));
export function CategoryFields({
  category,
  subtype,
  subtypes,
  onChange,
}: {
  category: CategoryId | null;
  subtype: string;
  subtypes: string[];
  onChange: (id: CategoryId, subtype: string) => void;
}) {
  const id = useId();
  return (
    <div className="rw-stack">
      <div className="rw-category">
        {category && <CategoryIcon id={category} />}
        <Combobox
          label="Category"
          options={options}
          value={category}
          onChange={(v) => onChange(v, "")}
        />
      </div>
      {category === "RW22" ? (
        <Notice state="info" title="Unclassified issue">
          Describe the issue for moderation review.
        </Notice>
      ) : (
        category &&
        subtypes.length > 0 && (
          <Field id={id} label="Type of issue">
            {(props) => (
              <Select
                {...props}
                value={subtype}
                onChange={(e) => onChange(category, e.target.value)}
              >
                <option value="">Choose a type</option>
                {subtypes.map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </Select>
            )}
          </Field>
        )
      )}
    </div>
  );
}
export function ReportingGuidance() {
  return (
    <Notice state="warning" title="Report from a safe place">
      Stop safely before reporting. Stay out of traffic, even for a photo. Keep people and number
      plates out of view. Roadwatch Ghana is not an emergency service.
    </Notice>
  );
}
export function LocationField({
  value,
  onChange,
  onLocate,
  accuracy,
  busy,
  error,
}: {
  value: string;
  onChange: (value: string) => void;
  onLocate?: () => void;
  accuracy: Location["accuracyMetres"];
  busy?: boolean;
  error?: string;
}) {
  const id = useId();
  return (
    <Field
      id={id}
      label="Location"
      hint={
        accuracy === null
          ? "Accuracy unknown. Enter or correct the road manually."
          : "Estimated accuracy within " + accuracy + " m. Check the location."
      }
      error={error}
    >
      {(attrs) => (
        <div className="rw-stack">
          <div className="rw-search">
            <MapPin size={18} aria-hidden />
            <Input
              {...attrs}
              value={value}
              placeholder="Road or landmark"
              onChange={(e) => onChange(e.target.value)}
            />
          </div>
          {onLocate && (
            <Button variant="outline" loading={busy} onClick={onLocate}>
              <LocateFixed size={17} />
              Use current location
            </Button>
          )}
        </div>
      )}
    </Field>
  );
}
function Preview({ file }: { file: File }) {
  return (
    <div
      role="img"
      aria-label={"Local preview of " + file.name}
      className="rw-preview"
      ref={(element) => {
        if (!element) return;
        const url = URL.createObjectURL(file);
        element.style.backgroundImage = "url(" + url + ")";
        return () => URL.revokeObjectURL(url);
      }}
    />
  );
}
export function EvidenceInput({
  file,
  onChange,
  maxBytes,
  progress,
  disabled,
}: {
  file: File | null;
  onChange: (file: File | null) => void;
  maxBytes: number;
  progress?: number;
  disabled?: boolean;
}) {
  const [error, setError] = useState("");
  const id = useId();
  return (
    <div className="rw-stack">
      <label className="rw-upload">
        <Camera size={23} aria-hidden />
        Choose a photo
        <small>JPEG, PNG or WebP · up to {maxBytes / 1_000_000} MB</small>
        <input
          type="file"
          className="sr-only"
          disabled={disabled}
          accept="image/jpeg,image/png,image/webp"
          aria-invalid={!!error}
          aria-describedby={error ? id : undefined}
          onChange={(e) => {
            const f = e.target.files?.[0];
            e.target.value = "";
            if (!f) return;
            if (
              !["image/jpeg", "image/png", "image/webp"].includes(f.type) ||
              !f.size ||
              f.size > maxBytes
            ) {
              setError("Choose a supported, non-empty photo within the size limit.");
              return;
            }
            setError("");
            onChange(f);
          }}
        />
      </label>
      {error && (
        <p className="text-danger" id={id} role="alert">
          {error}
        </p>
      )}
      {file && (
        <>
          <Preview file={file} key={file.name + file.lastModified} />
          <div className="rw-between">
            <small>
              {file.name} · {file.size} bytes · Local preview
            </small>
            <Button
              disabled={disabled}
              variant="outline"
              onClick={() => {
                setError("");
                onChange(null);
              }}
            >
              Remove photo
            </Button>
          </div>
          {progress !== undefined && <Progress label="Upload progress" value={progress} />}
        </>
      )}
    </div>
  );
}
export function EvidenceMetadata({
  evidence,
}: {
  evidence: Pick<Evidence, "kind" | "capturedAt" | "privacyState">;
}) {
  return (
    <Details
      items={{
        Type: evidence.kind,
        Captured: evidence.capturedAt,
        "Privacy processing": evidence.privacyState,
      }}
    />
  );
}
export function Submission({ sync }: { sync: LocalDraft["sync"] }) {
  switch (sync.state) {
    case "local-draft":
      return (
        <Notice state="info" title="Local draft">
          Saved on this device only.
        </Notice>
      );
    case "queued":
      return (
        <Notice state="offline" title="Queued on this device">
          Waiting for a connection. Not submitted.
        </Notice>
      );
    case "synchronizing":
      return (
        <Notice state="loading" title="Sending">
          Waiting for service acceptance.
        </Notice>
      );
    case "failed":
      return (
        <Notice state="error" title="Submission failed">
          Your draft remains on this device.
        </Notice>
      );
    case "conflict":
      return <Notice state="conflict">Compare changes before retrying.</Notice>;
    case "accepted":
      return (
        <Notice state="success" title="Report received">
          Reference <code>{sync.serverReference}</code>
        </Notice>
      );
  }
}
