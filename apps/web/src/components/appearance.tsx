"use client";
import { useSyncExternalStore } from "react";
import { Moon, Sun, Monitor } from "lucide-react";
const choices = ["system", "light", "dark"] as const;
type Mode = (typeof choices)[number];
const event = "rw-appearance";
const key = "rw:appearance";
function mode(): Mode {
  const value = document.documentElement.dataset.preference;
  return value === "light" || value === "dark" ? value : "system";
}
function apply(value: Mode) {
  const root = document.documentElement;
  root.dataset.preference = value;
  root.dataset.tone =
    value === "system"
      ? window.matchMedia("(prefers-color-scheme: dark)").matches
        ? "dark"
        : "light"
      : value;
  window.dispatchEvent(new Event(event));
}
function subscribe(listener: () => void) {
  const media = window.matchMedia("(prefers-color-scheme: dark)");
  function update() {
    if (mode() === "system") apply("system");
  }
  function sync(e: StorageEvent) {
    if (e.key === key)
      apply(e.newValue === "dark" || e.newValue === "light" ? e.newValue : "system");
  }
  window.addEventListener(event, listener);
  window.addEventListener("storage", sync);
  media.addEventListener("change", update);
  return () => {
    window.removeEventListener(event, listener);
    window.removeEventListener("storage", sync);
    media.removeEventListener("change", update);
  };
}
export function Appearance() {
  const value = useSyncExternalStore(subscribe, mode, () => "system" as const);
  const Icon = { system: Monitor, light: Sun, dark: Moon }[value];
  return (
    <label className="rw-appearance">
      <Icon size={18} aria-hidden />
      <select
        aria-label="Appearance"
        value={value}
        onChange={(e) => {
          const next = e.target.value as Mode;
          apply(next);
          try {
            localStorage.setItem(key, next);
          } catch {
            /* The selection still applies to this tab. */
          }
        }}
      >
        {choices.map((choice) => (
          <option key={choice} value={choice}>
            {choice[0].toUpperCase() + choice.slice(1)}
          </option>
        ))}
      </select>
    </label>
  );
}
