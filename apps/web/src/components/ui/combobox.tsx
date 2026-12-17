"use client";
import { useId, useState } from "react";
import { Input } from "./controls";
export function Combobox<T extends string>({
  options,
  value,
  onChange,
  label,
  disabled,
}: {
  options: readonly { id: T; label: string }[];
  value: T | null;
  onChange: (value: T) => void;
  label: string;
  disabled?: boolean;
}) {
  const id = useId();
  const [query, setQuery] = useState<string | null>(null);
  const [active, setActive] = useState(0);
  const filtered = options.filter((o) =>
    o.label.toLowerCase().includes((query ?? "").toLowerCase()),
  );
  const open = query !== null && !disabled;
  function choose(index: number) {
    const item = filtered[index];
    if (item) {
      onChange(item.id);
      setQuery(null);
    }
  }
  function move(index: number) {
    const n = (index + filtered.length) % Math.max(filtered.length, 1);
    setActive(n);
    requestAnimationFrame(() =>
      document.getElementById(id + "-" + n)?.scrollIntoView?.({ block: "nearest" }),
    );
  }
  return (
    <div className="rw-combo rw-label">
      <label htmlFor={id}>{label}</label>
      <Input
        id={id}
        disabled={disabled}
        role="combobox"
        aria-controls={open ? id + "-list" : undefined}
        aria-expanded={open}
        aria-autocomplete="list"
        aria-activedescendant={open && filtered[active] ? id + "-" + active : undefined}
        value={query ?? options.find((o) => o.id === value)?.label ?? ""}
        onFocus={(e) => e.currentTarget.select()}
        onClick={() => {
          if (!open) {
            setQuery("");
            setActive(0);
          }
        }}
        onBlur={() => setQuery(null)}
        onChange={(e) => {
          setQuery(e.target.value);
          setActive(0);
        }}
        onKeyDown={(e) => {
          if (e.key === "ArrowDown" || e.key === "ArrowUp") {
            e.preventDefault();
            if (!open) {
              setQuery("");
              move(e.key === "ArrowDown" ? 0 : options.length - 1);
            } else move(active + (e.key === "ArrowDown" ? 1 : -1));
          } else if (open && e.key === "Enter") {
            e.preventDefault();
            choose(active);
          } else if (open && e.key === "Escape") {
            e.preventDefault();
            e.stopPropagation();
            setQuery(null);
          }
        }}
      />
      {open && (
        <div className="rw-float">
          <ul id={id + "-list"} role="listbox" aria-label={label}>
            {filtered.map((o, i) => (
              <li
                id={id + "-" + i}
                role="option"
                key={o.id}
                aria-selected={i === active}
                onMouseDown={(e) => e.preventDefault()}
                onClick={() => choose(i)}
              >
                {o.label}
              </li>
            ))}
          </ul>
          {!filtered.length && <p role="status">No matches</p>}
        </div>
      )}
    </div>
  );
}
