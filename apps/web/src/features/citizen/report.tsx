"use client";
import { useState, useRef, useEffect } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { useForm, useWatch } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { ArrowLeft, ArrowRight } from "lucide-react";
import {
  Button,
  SearchInput,
  Field,
  Input,
  Select,
  Textarea,
  TextLink,
  Choice,
} from "@/components/ui/controls";
import { Notice, Progress } from "@/components/ui/feedback";
import { Details } from "@/components/patterns/details";
import { CategoryIcon } from "@/features/reporting/category-icon";
import { ReportingGuidance, Submission } from "@/features/reporting/controls";
import { categories, type CategoryId } from "@/features/reporting/taxonomy";
import { catalogue } from "@/features/reporting/subtypes";
import { initial, submission, type Observation } from "@/features/reporting/observation";
import { createLocalDraft, type LocalDraft } from "@/lib/persistence/drafts";
import { Location } from "./location";
import { EvidencePicker, type Attachment } from "./evidence";
import { suggestions, type OwnedReport } from "./service";
import { titleFor } from "./common";
import { deliver } from "./delivery";
import { useCitizen } from "./area";
export default function Report() {
  const params = useSearchParams();
  const draftId = params.get("draft");
  const w = useCitizen();
  if (draftId && w.storage === undefined) return <Notice state="loading" />;
  return <Editor key={draftId ?? "new"} draftId={draftId} />;
}
function Editor({ draftId }: { draftId: string | null }) {
  const w = useCitizen();
  const router = useRouter();
  const [saved] = useState(() => w.items.find((d) => d.id === draftId));
  const [base] = useState(() => saved ?? createLocalDraft(w.scope, "RW01", ""));
  const [step, setStep] = useState(saved ? 2 : 1),
    [query, search] = useState("");
  const [files, setFiles] = useState<Attachment[]>([]);
  const [missing, discard] = useState(saved?.observation?.media ?? []);
  const [progress, setProgress] = useState(0),
    [error, setError] = useState(""),
    [note, setNote] = useState("");
  const [queued, setQueued] = useState(false),
    [receipt, accept] = useState<OwnedReport>();
  const cancel = useRef(false),
    lock = useRef(false),
    heading = useRef<HTMLHeadingElement>(null);
  const form = useForm<Observation>({
    resolver: zodResolver(submission),
    defaultValues: saved?.observation ?? { ...initial(base.categoryId), description: base.note },
  });
  const {
    register,
    setValue,
    getValues,
    handleSubmit,
    formState: { errors, isDirty },
  } = form;
  const v = useWatch({ control: form.control }) as Observation;
  const types = catalogue[v.category].types;
  const [ai, setAi] = useState("Low confidence");
  useEffect(() => {
    heading.current?.focus();
    window.scrollTo(0, 0);
  }, [step, queued, receipt]);
  useEffect(() => {
    cancel.current = false;
    function warn(e: BeforeUnloadEvent) {
      e.preventDefault();
      e.returnValue = true;
    }
    if (isDirty && !receipt && !queued) window.addEventListener("beforeunload", warn);
    return () => {
      cancel.current = true;
      window.removeEventListener("beforeunload", warn);
    };
  }, [isDirty, receipt, queued]);
  if (draftId && !saved)
    return (
      <Notice state="unavailable">
        Draft unavailable for this account. <TextLink href="/citizen/reports">My reports</TextLink>
      </Notice>
    );
  function choose(id: CategoryId) {
    if (v.category !== id) {
      setValue("subtype", "");
      setValue("traffic", "Unknown");
      setValue("obstruction", "");
      setValue("match", "");
      setValue("decision", "none");
    }
    setValue("category", id, { shouldDirty: true });
    setStep(2);
  }
  function payload(): LocalDraft {
    const o = getValues();
    return {
      ...base,
      categoryId: o.category,
      updatedAt: new Date().toISOString(),
      observation: { ...o, media: [...missing, ...files.map((f) => f.kind)] },
      sync: { state: "local-draft" },
    };
  }
  async function save() {
    if (!w.data.prefs.local) return setError("Local saving is disabled in Account.");
    if (await w.local(payload())) {
      setNote("Saved on this device. Reattach files when resuming.");
      setError("");
    }
  }
  const candidates = suggestions(v);
  async function send() {
    if (lock.current) return;
    setError("");
    setNote("");
    if (missing.length)
      return setError("Remove missing attachments or reattach them before sending.");
    if (files.some((f) => f.state !== "ready"))
      return setError("Finish preparing or remove unavailable files.");
    if (candidates.length && v.decision === "none")
      return setError("Choose how to handle the possible match. You can select Unsure.");
    lock.current = true;
    cancel.current = false;
    try {
      const d = payload();
      if (!w.offline)
        for (let i = 1; i <= 5; i++) {
          setProgress(i * 20);
          await new Promise((resolve) => setTimeout(resolve, 155));
          if (cancel.current || !w.current()) {
            setNote("Cancelled before submission. Your entries are still here.");
            return;
          }
        }
      const result = await deliver(w, d);
      if (!w.current()) return;
      if (result) accept(result);
      else setQueued(true);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Submission failed. Retry when connected.");
    } finally {
      lock.current = false;
      setProgress(0);
    }
  }
  if (receipt || queued)
    return (
      <section className="cw-form rw-stack">
        <h1 tabIndex={-1} ref={heading}>
          {receipt ? "Report received" : "Waiting to send"}
        </h1>
        <Submission
          sync={
            receipt
              ? {
                  state: "accepted",
                  serverReference: receipt.reference,
                  acceptedAt: receipt.submitted,
                }
              : { state: "queued" }
          }
        />
        <p>
          {receipt
            ? "Simulated acceptance. A reviewer would check your observation next."
            : "Reconnect and retry in My reports. Attachments must be reselected."}
        </p>
        <TextLink href={receipt ? "/citizen/reports/" + receipt.id : "/citizen/reports#device"}>
          {receipt ? "Track report" : "View queue"}
        </TextLink>
      </section>
    );
  const options = categories.filter((c) =>
    [c.title, c.id, ...catalogue[c.id].types]
      .join(" ")
      .toLowerCase()
      .includes(query.trim().toLowerCase()),
  );
  const obstruction = ["RW05", "RW16", "RW17", "RW18", "RW19", "RW20"].includes(v.category);
  const steps = ["Issue", "Details", "Review"];
  return (
    <div className="cw-work">
      <aside>
        <TextLink href="/citizen">Overview</TextLink>
        <ol className="cw-steps">
          {steps.map((s, i) => (
            <li key={s} aria-current={step === i + 1 ? "step" : undefined}>
              {s}
              <small>
                {
                  [
                    step > 1 ? titleFor(v.category) : "Select an issue",
                    "Location and evidence",
                    "Confirm before sending",
                  ][i]
                }
              </small>
            </li>
          ))}
        </ol>
      </aside>
      <section className="rw-stack cw-form">
        <div className="rw-between">
          <small>
            Step {step} of 3 · {saved ? "Continue report" : "New report"}
          </small>
          {step > 1 && (
            <Button disabled={!!progress} variant="outline" onClick={save}>
              Save draft
            </Button>
          )}
        </div>
        <h1 tabIndex={-1} ref={heading}>
          {["What did you see?", "Report details", "Review report"][step - 1]}
        </h1>
        {note && <Notice state="info" title={note} />}
        {step === 1 ? (
          <>
            <ReportingGuidance />
            <SearchInput
              aria-label="Search categories"
              placeholder="Search for potholes, drains, signs…"
              value={query}
              onChange={(e) => search(e.target.value)}
            />
            {!options.length && (
              <Notice state="empty">Try a different description or clear the search.</Notice>
            )}
            {[...new Set(options.map((c) => catalogue[c.id].group))].map((group) => (
              <section key={group} className="rw-stack">
                <h2>{group.slice(10)}</h2>
                <div className="cw-types">
                  {options
                    .filter((c) => catalogue[c.id].group === group)
                    .map((c) => (
                      <button key={c.id} className="cw-select" onClick={() => choose(c.id)}>
                        <CategoryIcon id={c.id} />
                        <span>
                          <b>{c.title}</b>
                          <small>{catalogue[c.id].types.slice(0, 2).join(" · ")}</small>
                        </span>
                      </button>
                    ))}
                </div>
              </section>
            ))}
          </>
        ) : step === 2 ? (
          <form
            noValidate
            className="rw-stack cw-form"
            onSubmit={handleSubmit(
              () => {
                setError("");
                setNote("");
                setStep(3);
              },
              () => setError("Check the highlighted fields before review."),
            )}
          >
            <small>
              Stay out of traffic. Take photos only when safe. For emergencies, seek emergency
              assistance directly.
            </small>
            <Field id="category" label="Category">
              {(a) => (
                <Select
                  {...a}
                  value={v.category}
                  onChange={(e) => choose(e.target.value as CategoryId)}
                >
                  {categories.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.title}
                    </option>
                  ))}
                </Select>
              )}
            </Field>
            {v.category === "RW22" ? (
              <Notice state="info" title="Unlisted issues only">
                Describe what you saw. Moderators may reclassify this observation.
              </Notice>
            ) : (
              <Field id="subtype" label="Type of issue" error={errors.subtype?.message}>
                {(a) => (
                  <Select {...a} {...register("subtype")}>
                    <option value="">Unsure</option>
                    {types.map((t) => (
                      <option key={t}>{t}</option>
                    ))}
                  </Select>
                )}
              </Field>
            )}
            <Location form={form} />
            {missing.length > 0 && (
              <Notice state="warning" title="Attachments missing">
                {missing.join(", ")}. Files were not stored.{" "}
                <Button variant="outline" onClick={() => discard([])}>
                  Remove missing attachments
                </Button>
              </Notice>
            )}
            <EvidencePicker items={files} setItems={setFiles} />
            {v.category === "RW01" &&
              files.some((f) => f.kind === "photo" && f.state === "ready") && (
                <div className="cw-aside rw-stack">
                  <label>
                    Pothole assistant · simulation
                    <Select value={ai} onChange={(e) => setAi(e.target.value)}>
                      <option>Low confidence</option>
                      <option>Clear example</option>
                      <option>Unavailable</option>
                    </Select>
                  </label>
                  <p role="status">
                    {ai === "Unavailable"
                      ? "Assessment unavailable. Continue manually."
                      : ai === "Low confidence"
                        ? "Possible pothole · low confidence. Detail is unclear. Retake only if safe or continue for human review."
                        : "Possible pothole · high confidence example. Suggested severity Moderate. Human verification required."}
                  </p>
                  <small>
                    No model ran. Confidence describes detection, separate from severity and repair
                    priority.
                  </small>
                </div>
              )}
            <Field
              id="description"
              label={v.category === "RW22" ? "Description (required)" : "Description"}
              error={errors.description?.message}
            >
              {(a) => (
                <Textarea {...a} {...register("description")} placeholder="Describe what you saw" />
              )}
            </Field>
            <Field
              id="observed"
              label="Observed date and time · Ghana"
              error={errors.observed?.message}
            >
              {(a) => <Input type="datetime-local" {...a} {...register("observed")} />}
            </Field>
            <div className="cw-tools">
              <label>
                Recurrence
                <Select {...register("recurrence")}>
                  <option>Unknown</option>
                  <option>First noticed</option>
                  <option>Recurring</option>
                </Select>
              </label>
              <label>
                Traffic impact
                <Select {...register("traffic")}>
                  <option>Unknown</option>
                  <option>None seen</option>
                  <option>Slower traffic</option>
                  <option>Blocked route</option>
                </Select>
              </label>
            </div>
            {(obstruction || v.traffic === "Blocked route") && (
              <label>
                What is obstructed?
                <Input {...register("obstruction")} />
              </label>
            )}
            <div className="rw-between">
              <Button variant="quiet" onClick={() => setStep(1)}>
                <ArrowLeft size={16} />
                Back
              </Button>
              <Button type="submit">
                Review report
                <ArrowRight size={16} />
              </Button>
            </div>
          </form>
        ) : (
          <>
            <Details
              items={{
                Issue: titleFor(v.category),
                Type: v.subtype || "Unsure",
                Location:
                  [v.road, v.landmark, v.district, v.region, v.lat, v.lng]
                    .filter(Boolean)
                    .join(" · ") +
                  " (" +
                  v.source +
                  ", unverified)",
                Observed: v.observed.replace("T", " ") + " GMT",
                Description: v.description || "None",
                Evidence: files.length + " local files",
                Recurrence: v.recurrence,
                Traffic: [v.traffic, v.obstruction].filter(Boolean).join(" · "),
              }}
            />
            {candidates.length ? (
              <fieldset className="rw-stack">
                <legend>Possible match</legend>
                <p>
                  Compare the actual defect. The same road can have separate problems. Photos are
                  withheld pending privacy review.
                </p>
                {candidates.map((p) => (
                  <Choice
                    key={p.id}
                    kind="radio"
                    name="decision"
                    label={"Confirm " + p.title + " · " + p.road + " · " + p.stage}
                    checked={v.match === p.id}
                    onChange={() => {
                      setValue("decision", "confirm");
                      setValue("match", p.id);
                    }}
                  />
                ))}
                {(["different", "uncertain"] as const).map((d) => (
                  <Choice
                    key={d}
                    kind="radio"
                    name="decision"
                    checked={v.decision === d}
                    label={
                      d === "different"
                        ? "This is a different issue"
                        : "Unsure · let a reviewer check"
                    }
                    onChange={() => {
                      setValue("match", "");
                      setValue("decision", d);
                    }}
                  />
                ))}
              </fieldset>
            ) : (
              <p>No suggested match. A reviewer can still associate this submission.</p>
            )}
            <small>
              Simulation only. No live report or file will be sent. A queued item still needs
              service acceptance.
            </small>
            {progress ? (
              <>
                <Progress label="Simulating transfer" value={progress} />
                <Button
                  onClick={() => {
                    cancel.current = true;
                  }}
                >
                  Cancel transfer
                </Button>
              </>
            ) : (
              <div className="rw-between">
                <Button
                  variant="outline"
                  onClick={() => {
                    setError("");
                    setStep(2);
                  }}
                >
                  Back
                </Button>
                <Button onClick={send}>
                  {w.offline ? "Queue report" : error ? "Retry submission" : "Submit report"}
                </Button>
              </div>
            )}
          </>
        )}
        {error && <Notice state="error" title={error} />}
        {step > 1 && (
          <Button
            variant="quiet"
            onClick={async () => {
              if (await w.local(payload())) router.push("/citizen/reports");
            }}
            disabled={!!progress || !w.data.prefs.local}
          >
            Save and exit
          </Button>
        )}
      </section>
    </div>
  );
}
