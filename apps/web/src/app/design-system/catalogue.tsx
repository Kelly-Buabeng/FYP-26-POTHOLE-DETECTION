"use client";
import { PasswordInput } from "@/components/ui/password";
import { useState } from "react";
import { MoreHorizontal, HelpCircle, ArrowRight } from "lucide-react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { Wordmark } from "@/components/brand";
import { Appearance } from "@/components/appearance";
import {
  Button,
  Choice,
  Field,
  FieldGroup,
  IconButton,
  Input,
  Textarea,
  TextLink,
} from "@/components/ui/controls";
import { Notice, Skeleton } from "@/components/ui/feedback";
import { Panel, Confirm, Popout, ActionMenu, Hint, TabGroup } from "@/components/ui/overlays";
import { PageHeader, Breadcrumbs, NotificationIndicator } from "@/components/patterns/layout";
import { ReportingStudy } from "./reporting-study";
import { OperationsStudy, MapStudy, AnalysisStudy } from "./data-studies";
import "./catalogue.css";

const schema = z.object({ name: z.string().trim().min(1, "Enter a label.") });
function Controls() {
  const [result, setResult] = useState("");
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<z.infer<typeof schema>>({ resolver: zodResolver(schema) });
  return (
    <div className="rw-grid">
      <form
        className="rw-stack"
        noValidate
        onSubmit={handleSubmit(
          () => setResult("Validated locally. No data sent."),
          () => setResult(""),
        )}
      >
        <h2>Inputs</h2>
        <Field id="name" label="Label" hint="For this example only" error={errors.name?.message}>
          {(attrs) => <Input {...attrs} {...register("name")} />}
        </Field>
        <Field id="note" label="Note">
          {(attrs) => <Textarea {...attrs} />}
        </Field>
        <div className="rw-actions">
          <Button type="submit">
            Validate <ArrowRight size={16} />
          </Button>
          <Button variant="outline" disabled>
            Disabled
          </Button>
          <Button loading>Saving</Button>
        </div>
        <p role="status">{result}</p>
      </form>
      <section className="rw-stack">
        <h2>Preferences</h2>
        <FieldGroup legend="Density">
          <div className="rw-actions">
            <Choice label="Comfortable" kind="radio" defaultChecked name="density" />
            <Choice label="Compact" kind="radio" name="density" />
          </div>
        </FieldGroup>
        <Choice label="Include archived records" />
        <Choice label="Reduce data use" kind="switch" />
        <Field id="specimen-secret" label="Sample password" hint="Fictional characters only.">
          {(attrs) => <PasswordInput {...attrs} autoComplete="off" />}
        </Field>
        <Field id="date" label="Date">
          {(attrs) => <Input type="date" {...attrs} />}
        </Field>
        <Field id="time" label="Local time">
          {(attrs) => <Input type="time" {...attrs} />}
        </Field>
      </section>
      <section className="rw-stack">
        <h2>Actions</h2>
        <div className="rw-actions">
          {(["dialog", "drawer", "sheet"] as const).map((kind) => (
            <Panel
              key={kind}
              kind={kind}
              trigger={<Button variant="outline">Open {kind}</Button>}
              title="Review changes"
              description="This example keeps focus inside until dismissed."
            >
              <Choice label="Show details" />
            </Panel>
          ))}
          <Confirm
            trigger={<Button variant="danger">Discard draft</Button>}
            title="Discard this draft?"
            description="This is a demonstration. No saved draft will be deleted."
            action="Discard"
            onConfirm={() => setResult("Discard confirmed in example.")}
          />
          <Popout
            label="Notifications"
            trigger={
              <Button variant="outline">
                <NotificationIndicator count={2} />
              </Button>
            }
          >
            Two simulated updates
          </Popout>
          <ActionMenu
            label="Actions"
            trigger={
              <IconButton label="More actions">
                <MoreHorizontal />
              </IconButton>
            }
            items={[
              { label: "Inspect", onSelect: () => setResult("Inspect selected.") },
              { label: "Export", disabled: true, onSelect: () => {} },
            ]}
          />
          <Hint
            text="Only synthetic examples are shown"
            trigger={
              <IconButton label="Help">
                <HelpCircle size={19} />
              </IconButton>
            }
          />
        </div>
        <TextLink href="/">Public information</TextLink>
        <div className="rw-inset rw-stack" data-tone="dark">
          <Wordmark />
          <Wordmark compact />
          <small>Dark surface · Compact navigation</small>
        </div>
      </section>
    </div>
  );
}
function Feedback() {
  const [retry, setRetry] = useState(false);
  return (
    <div className="rw-grid">
      {(
        [
          "loading",
          "empty",
          "error",
          "success",
          "warning",
          "info",
          "restricted",
          "unavailable",
          "partial",
          "stale",
          "offline",
          "conflict",
          "expired",
        ] as const
      ).map((state) => (
        <Notice
          key={state}
          state={state === "error" && retry ? "info" : state}
          title={state === "error" && retry ? "Retry requested" : undefined}
          retry={state === "error" && !retry ? () => setRetry(true) : undefined}
        >
          {state === "loading" && <Skeleton />}
        </Notice>
      ))}
    </div>
  );
}
export function Catalogue() {
  return (
    <div className="rw-shell">
      <header className="rw-between">
        <Wordmark />
        <Breadcrumbs items={[{ title: "Home", href: "/" }, { title: "Components" }]} />
        <Appearance />
      </header>
      <main className="rw-stack catalogue" id="main-content" tabIndex={-1}>
        <PageHeader
          title="Design system"
          detail="Development only · Simulated data · Use synthetic files and values."
        />
        <div className="swatches">
          {["n950", "n800", "n500", "n200", "n50", "n0"].map((key, i) => (
            <span
              key={key}
              style={{
                background: "var(--" + key + ")",
                color: i < 3 ? "var(--n0)" : "var(--n950)",
              }}
            >
              {["Carbon", "Graphite", "Slate", "Ash", "Off-white", "White"][i]}
            </span>
          ))}
        </div>
        <TabGroup
          label="Component families"
          tabs={[
            { title: "Controls", body: <Controls /> },
            { title: "Reporting", body: <ReportingStudy /> },
            { title: "Operations", body: <OperationsStudy /> },
            { title: "Analytics", body: <AnalysisStudy /> },
            { title: "Map", body: <MapStudy /> },
            { title: "Feedback", body: <Feedback /> },
          ]}
        />
      </main>
    </div>
  );
}
