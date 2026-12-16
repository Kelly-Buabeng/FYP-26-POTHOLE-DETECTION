import { Suspense } from "react";
import { TextLink } from "@/components/ui/controls";
import { mockMode } from "@/config/environment";
import { EntryLinks } from "./entry-links";
import messages from "../../../messages/identity.en-GH.json";
export type Step = keyof typeof messages;
export function entryMetadata(step: Step) {
  return { title: messages[step][0] + " · Roadwatch Ghana", description: messages[step][1] };
}
export async function EntryPage({ step }: { step: Step }) {
  if (process.env.NODE_ENV === "development" && mockMode) {
    const Preview = (await import("./entry-preview")).default;
    return (
      <Suspense fallback={<p role="status">Preparing preview…</p>}>
        <Preview key={step} initial={step} />
      </Suspense>
    );
  }
  return (
    <section className="access-flow rw-stack">
      <h1>{messages[step][0]}</h1>
      <p>{messages[step][1]}</p>
      <div className="access-note">
        <strong>Service unavailable</strong>
        <p>Production authentication has not been connected. No credentials are collected here.</p>
      </div>
      <EntryLinks step={step} />
      <TextLink href="/help">Help and safety</TextLink>
    </section>
  );
}
