"use client";
import { useState, useCallback, useRef } from "react";
import dynamic from "next/dynamic";
import { useWatch, type UseFormReturn } from "react-hook-form";
import { Field, Choice, Button, Input } from "@/components/ui/controls";
import { LocationField } from "@/features/reporting/controls";
import type { Observation } from "@/features/reporting/observation";
import { useCitizen } from "./area";
export const StudyMap = dynamic(() => import("./map"), {
  ssr: false,
  loading: () => <p role="status">Preparing map…</p>,
});
export function Location({ form }: { form: UseFormReturn<Observation> }) {
  const {
    data: { prefs },
  } = useCitizen();
  const [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [map, show] = useState(false);
  const request = useRef(0);
  const {
    setValue,
    register,
    formState: { errors },
  } = form;
  const changed = useCallback(() => {
    request.current++;
    setBusy(false);
    setValue("confirmed", false);
    setValue("match", "");
    setValue("decision", "none");
  }, [setValue]);
  const adjust = useCallback(
    (lng: number, lat: number) => {
      changed();
      setValue("source", "adjusted");
      setValue("accuracy", null);
      setValue("lat", lat.toFixed(6));
      setValue("lng", lng.toFixed(6));
      setError("");
    },
    [changed, setValue],
  );
  function locate() {
    if (!navigator.geolocation) return setError("Location unavailable. Enter a road manually.");
    const token = ++request.current;
    setBusy(true);
    setError("");
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => {
        if (token !== request.current) return;
        changed();
        setValue("lat", String(coords.latitude));
        setValue("lng", String(coords.longitude));
        setValue("source", "device");
        setValue("accuracy", Math.ceil(coords.accuracy));
      },
      (e) => {
        if (token === request.current) {
          setBusy(false);
          setError(
            e.code === 1
              ? "Location permission denied. Enter a road or coordinates."
              : "Location unavailable. Enter a road manually.",
          );
        }
      },
      { timeout: 12000 },
    );
  }
  const v = useWatch({ control: form.control }) as Observation;
  const valid = v.lng && v.lat && Math.abs(+v.lng) <= 180 && Math.abs(+v.lat) <= 85;
  return (
    <section className="rw-stack">
      <LocationField
        value={v.road}
        onChange={(road) => {
          changed();
          setValue("road", road, { shouldValidate: true });
        }}
        onLocate={prefs.location ? locate : undefined}
        busy={busy}
        accuracy={v.accuracy}
        error={error || errors.road?.message}
      />
      <details open={!!errors.lat || !!errors.lng || v.source === "device" || undefined}>
        <summary>Adjust location and landmarks</summary>
        <div className="rw-stack">
          <small>
            {v.source === "device"
              ? "Device coordinates"
              : v.source === "adjusted"
                ? "Manually adjusted"
                : "Manual location"}{" "}
            · Unverified. Region and district lookup unavailable.
          </small>
          <Button variant="outline" aria-expanded={map} onClick={() => show(!map)}>
            {map ? "Hide map" : "Adjust on a synthetic map"}
          </Button>
          {map && <StudyMap adjust={adjust} pin={valid ? [+v.lng, +v.lat] : undefined} />}
          <div className="cw-tools">
            {(["lat", "lng", "landmark", "region", "district"] as const).map((key, i) => (
              <Field
                key={key}
                id={key}
                label={
                  ["Latitude", "Longitude", "Landmark", "Region (optional)", "District (optional)"][
                    i
                  ]
                }
                error={errors[key]?.message}
              >
                {(a) => (
                  <Input
                    {...a}
                    {...register(key, {
                      onChange: () => {
                        changed();
                        if (i < 2) {
                          setValue("source", "adjusted");
                          setValue("accuracy", null);
                        }
                      },
                    })}
                  />
                )}
              </Field>
            ))}
          </div>
        </div>
      </details>
      <Choice
        label="I’ve checked this location"
        {...register("confirmed")}
        aria-invalid={!!errors.confirmed}
        aria-describedby={errors.confirmed ? "confirm-error" : undefined}
      />
      {errors.confirmed && (
        <p id="confirm-error" role="alert">
          {errors.confirmed.message}
        </p>
      )}
    </section>
  );
}
