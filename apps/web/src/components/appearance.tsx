"use client";
import { useSyncExternalStore } from "react";
import { Moon, Sun, Monitor } from "lucide-react";
import { Popout } from "./ui/overlays";
import { Choice, IconButton } from "./ui/controls";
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
  update();
  return () => {
    window.removeEventListener(event, listener);
    window.removeEventListener("storage", sync);
    media.removeEventListener("change", update);
  };
}
export function useAppearanceMode() {
  return useSyncExternalStore(subscribe, mode, () => "system" as const);
}
export function Appearance() {
  const value = useAppearanceMode();
  const Icon = { system: Monitor, light: Sun, dark: Moon }[value];
  return (
    <Popout
      label="Appearance"
      trigger={
        <IconButton label={"Appearance: " + value}>
          <Icon size={19} aria-hidden />
        </IconButton>
      }
    >
      <fieldset>
        <legend>Appearance</legend>
        {choices.map((choice) => (
          <Choice
            key={choice}
            name="appearance"
            kind="radio"
            label={choice[0].toUpperCase() + choice.slice(1)}
            checked={value === choice}
            onChange={() => {
              apply(choice);
              try {
                localStorage.setItem(key, choice);
              } catch {
                /* Preference remains available in this tab. */
              }
            }}
          />
        ))}
      </fieldset>
    </Popout>
  );
}
