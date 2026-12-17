"use client";
import { useEffect, useRef, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { ArrowRight } from "lucide-react";
import { Button, TextLink } from "@/components/ui/controls";
import { useFoundation } from "@/components/providers";
import { simulate } from "@/mocks/entry-client";
import { scenarioFor } from "@/mocks/entry-scenario";
import { organizations, resolvePersona } from "@/mocks/fixtures";
import { EntryFields, fieldsFor, schemaFor, type Values } from "./entry-fields";
import { EntryLinks, isInstitutional } from "./entry-links";
import { canEnter } from "./access-boundary";
import { destination, signInPath } from "./destinations";
import MockIdentityControls from "./mock-identity-controls";
import type { Step } from "./entry-page";
import messages from "../../../messages/identity.en-GH.json";

const completed = {
  "verify-email": "Email verified in this simulation. Sign in to continue.",
  reset:
    "Password reset simulated. No credential was stored or changed. Sign in with the test details.",
  "institution-reset": "Reset simulated. Sign in again and complete the second check.",
  recovery: "If the address is eligible, recovery would continue by email. No email was sent.",
  "institution-recovery":
    "If the address is eligible, recovery would continue by email. No email was sent.",
};

function instructions(step: Step) {
  const { email, password, code, signIn } = fieldsFor(step);
  return [
    email ? (isInstitutional(step) ? "Use officer@example.test." : "Use ama@example.test.") : "",
    password
      ? signIn
        ? "Test password is preview-road."
        : "Choose a test password beginning with preview-."
      : "",
    code ? "Use 246810 for this simulation." : "",
  ]
    .join(" ")
    .trim();
}
export default function EntryPreview({ initial }: { initial: Step }) {
  const [step, setStep] = useState(initial);
  const [result, setResult] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);
  const [resends, setResends] = useState(0);
  const { store, mocksReady, mockStatus } = useFoundation();
  const params = useSearchParams();
  const router = useRouter();
  const authority = isInstitutional(step);
  const audience = authority ? "authority" : "citizen";
  const target = destination(audience, params.get("next"));
  const next = !authority && target !== "/citizen" ? "?next=" + encodeURIComponent(target) : "";
  const form = useForm<Values>({ resolver: zodResolver(schemaFor(step)), shouldUnregister: true });
  const {
    handleSubmit,
    setError,
    reset,
    formState: { errors, isSubmitting },
  } = form;
  const working = busy || isSubmitting;
  const active = useRef(false);
  const feedback = useRef<HTMLDivElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    active.current = true;
    return () => {
      active.current = false;
    };
  }, []);
  useEffect(() => {
    if (step !== initial || result) heading.current?.focus();
  }, [step, initial, result]);
  useEffect(() => {
    if (errors.root) feedback.current?.focus();
  }, [errors.root]);
  function fail(message: string) {
    setError("root", { message });
  }
  function advance(value: Step) {
    reset();
    setNotice("");
    setResult("");
    setStep(value);
  }
  async function submit(values: Values) {
    setNotice("");
    const revision = store.getState().revision;
    try {
      const outcome = await simulate(step, scenarioFor(step, values));
      if (!active.current || revision !== store.getState().revision) return;
      switch (outcome) {
        case "restricted":
          return fail(
            "This account is restricted or suspended. Contact " +
              (authority ? "your institutional administrator." : "support when available."),
          );
        case "unassigned":
          return fail(
            "No active organisation is available. Ask your administrator to check your membership.",
          );
        case "invalid":
          return fail(
            step === "invitation"
              ? "Invitation not recognised. Check the code or ask your administrator for another invitation."
              : values.code
                ? "That code was not accepted. Check it and try again."
                : "Email or password not recognised. Try again or use password recovery.",
          );
        case "expired":
          return fail(
            step === "invitation" || step === "activate"
              ? "Invitation expired. Request another from your institution."
              : step === "verify-email"
                ? "Verification expired. Request another code below."
                : step.endsWith("reset")
                  ? "Recovery expired. Request a new code."
                  : "This check has expired. Return to authority sign-in to start again.",
          );
        case "pending":
          return router.push(authority ? "/authority/auth/verify" : "/auth/verify-email" + next);
        case "challenge":
          return router.push("/authority/auth/mfa");
        case "multi":
        case "officer":
        case "citizen": {
          if ((step !== "mfa" && step !== "sign-in") || authority !== (outcome !== "citizen"))
            return fail("Unexpected sign-in response. Start again.");
          const session = resolvePersona(outcome);
          if (!canEnter(session, audience))
            return fail("Access is unavailable. Check your account.");
          if (!(await store.getState().end()))
            return fail("Finish the storage cleanup before signing in.");
          if (!active.current || store.getState().revision !== revision + 1) return;
          store.getState().replace(session);
          router.replace(target);
          return;
        }
        case "accepted":
          switch (step) {
            case "register":
              return router.push("/auth/verify-email" + next);
            case "invitation":
              return advance("activate");
            case "activate":
              return router.push("/authority/auth/verify");
            default:
              if (step in completed) {
                reset();
                setResult(completed[step as keyof typeof completed]);
                return;
              }
              return fail("This step could not be confirmed. Try again.");
          }
      }
    } catch {
      if (active.current)
        fail("The preview service is unavailable. Check your connection and try again.");
    }
  }
  async function secondary(action: "cancel" | "resend") {
    setBusy(true);
    setNotice("");
    form.clearErrors();
    try {
      if ((await simulate(action, "normal")) !== "accepted") throw Error();
      if (action === "cancel") router.replace("/authority/auth/sign-in");
      else {
        reset();
        setResends((n) => n + 1);
        setNotice("A new code was requested in the simulation. No email was sent.");
      }
    } catch {
      fail("Could not complete the request. Try again.");
    } finally {
      setBusy(false);
    }
  }
  const recovery = step === "recovery" || step === "institution-recovery";
  const { signIn } = fieldsFor(step);
  const [title, description, action] = messages[step];
  return (
    <section className="access-flow rw-stack">
      <h1 ref={heading} tabIndex={-1}>
        {result ? (recovery ? "Recovery requested" : "Check complete") : title}
      </h1>
      {result ? (
        <>
          <p role="status">{result}</p>
          {recovery ? (
            authority ? (
              <Button onClick={() => advance("institution-reset")}>Continue to reset</Button>
            ) : (
              <TextLink href={"/auth/reset" + next}>Continue to reset</TextLink>
            )
          ) : (
            <TextLink href={signInPath(audience) + next}>Continue to sign-in</TextLink>
          )}
          {recovery && (
            <Button
              variant="quiet"
              onClick={() => {
                setResult("");
                reset();
              }}
            >
              Try another address
            </Button>
          )}
        </>
      ) : (
        <>
          <p>{description}</p>
          {step === "activate" && <strong>{organizations[0].name} · Invited officer</strong>}
          <div className="access-note">
            <strong>Simulation only</strong>
            <p>{instructions(step)} Never enter real credentials.</p>
          </div>
          {mockStatus !== "ready" && (
            <p role="status">
              {mockStatus === "failed"
                ? "Service unavailable. Reload to retry."
                : "Preparing preview…"}
            </p>
          )}
          <form
            key={step}
            method="post"
            noValidate
            className="rw-stack"
            onSubmit={(event) => void handleSubmit(submit)(event)}
          >
            <EntryFields step={step} form={form} />
            {errors.root && (
              <div className="text-danger" role="alert" ref={feedback} tabIndex={-1}>
                {errors.root.message}
              </div>
            )}
            {notice && (
              <p key={resends} role="status">
                {notice}
              </p>
            )}
            <Button
              size="large"
              type="submit"
              disabled={!mocksReady || busy}
              loading={isSubmitting}
            >
              {action}
              <ArrowRight size={17} aria-hidden />
            </Button>
            {step === "verify-email" && (
              <Button
                variant="outline"
                disabled={working || !mocksReady}
                onClick={() => secondary("resend")}
              >
                Resend verification code
              </Button>
            )}
            {step === "mfa" && (
              <Button disabled={working} variant="quiet" onClick={() => secondary("cancel")}>
                Cancel sign-in
              </Button>
            )}
          </form>
        </>
      )}
      {step !== "mfa" && !result && <EntryLinks step={step} next={next} />}
      {signIn && (
        <details>
          <summary>Development tools</summary>
          <MockIdentityControls />
        </details>
      )}
    </section>
  );
}
