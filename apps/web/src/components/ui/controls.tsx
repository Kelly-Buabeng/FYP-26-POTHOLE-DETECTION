import type { ComponentProps, ReactNode } from "react";
import Link from "next/link";
import { LoaderCircle, Search } from "lucide-react";
type ButtonProps = ComponentProps<"button"> & {
  variant?: "primary" | "outline" | "quiet" | "danger";
  size?: "compact" | "regular" | "large";
  loading?: boolean;
};
export function Button({
  variant = "primary",
  size = "regular",
  loading,
  disabled,
  children,
  className = "",
  ...props
}: ButtonProps) {
  return (
    <button
      type="button"
      className={"rw-btn " + className}
      data-variant={variant}
      data-size={size}
      disabled={disabled || loading}
      aria-busy={loading}
      {...props}
    >
      {loading && <LoaderCircle aria-hidden size={16} className="rw-spin" />}
      {children}
    </button>
  );
}
export function IconButton({ label, ...props }: ButtonProps & { label: string }) {
  return <Button variant="quiet" {...props} aria-label={label} data-icon />;
}
export function TextLink(props: ComponentProps<typeof Link>) {
  return <Link {...props} className={"rw-link " + (props.className ?? "")} />;
}
export function Input(props: ComponentProps<"input">) {
  return <input {...props} className={"rw-field " + (props.className ?? "")} />;
}
export function SearchInput(props: ComponentProps<typeof Input>) {
  return (
    <div className="rw-search">
      <Search aria-hidden size={17} />
      <Input {...props} type="search" />
    </div>
  );
}
export function Textarea(props: ComponentProps<"textarea">) {
  return <textarea rows={3} {...props} className={"rw-field " + (props.className ?? "")} />;
}
export function Select(props: ComponentProps<"select">) {
  return <select {...props} className={"rw-field " + (props.className ?? "")} />;
}
type ChoiceProps = Omit<ComponentProps<"input">, "type"> & {
  label: ReactNode;
  kind?: "radio" | "checkbox" | "switch";
};
export function Choice({ label, kind = "checkbox", ...props }: ChoiceProps) {
  return (
    <label className="rw-choice">
      <input
        {...props}
        type={kind === "radio" ? kind : "checkbox"}
        role={kind === "switch" ? "switch" : undefined}
      />
      {label}
    </label>
  );
}
export function FieldGroup({ legend, children }: { legend: string; children: ReactNode }) {
  return (
    <fieldset className="rw-stack">
      <legend>{legend}</legend>
      {children}
    </fieldset>
  );
}
export function Field({
  id,
  label,
  hint,
  error,
  children,
}: {
  id: string;
  label: string;
  hint?: string;
  error?: string;
  children: (props: {
    id: string;
    "aria-invalid": boolean;
    "aria-describedby"?: string;
  }) => ReactNode;
}) {
  const description = [hint && id + "-hint", error && id + "-error"].filter(Boolean).join(" ");
  return (
    <div className="rw-label">
      <label htmlFor={id}>{label}</label>
      {children({ id, "aria-invalid": !!error, "aria-describedby": description || undefined })}
      {hint && <small id={id + "-hint"}>{hint}</small>}
      {error && (
        <span className="text-danger" id={id + "-error"} role="alert">
          {error}
        </span>
      )}
    </div>
  );
}
