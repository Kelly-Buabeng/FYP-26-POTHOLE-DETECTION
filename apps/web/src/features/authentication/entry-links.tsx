import { TextLink } from "@/components/ui/controls";
import type { Step } from "./entry-page";
import { signInPath } from "./destinations";
export function isInstitutional(step: Step) {
  return [
    "institution",
    "invitation",
    "activate",
    "verify",
    "mfa",
    "institution-recovery",
    "institution-reset",
  ].includes(step);
}
export function EntryLinks({ step, next = "" }: { step: Step; next?: string }) {
  const authority = isInstitutional(step);
  const signIn = signInPath(authority ? "authority" : "citizen") + next;
  return (
    <nav className="entry-links" aria-label="Account options">
      {step === "sign-in" ? (
        <>
          <TextLink href={"/auth/recovery" + next}>Forgot your password?</TextLink>
          <TextLink href={"/auth/register" + next}>Create a citizen account</TextLink>
          <TextLink href="/authority/auth/sign-in">Authority sign-in</TextLink>
          <small>Google sign-in is not connected.</small>
        </>
      ) : step === "institution" ? (
        <>
          <TextLink href="/authority/auth/recovery">Forgot your password?</TextLink>
          <TextLink href="/authority/auth/invitation">Accept an invitation</TextLink>
          <TextLink href="/auth/sign-in">Citizen sign-in</TextLink>
        </>
      ) : (
        <>
          {step === "register" && (
            <p>
              Read the draft <TextLink href="/privacy">privacy notice</TextLink> and{" "}
              <TextLink href="/terms">terms of use</TextLink>.
            </p>
          )}
          {(step === "reset" || step === "institution-reset") && (
            <TextLink href={authority ? "/authority/auth/recovery" : "/auth/recovery" + next}>
              Request a new code
            </TextLink>
          )}
          <TextLink href={signIn}>
            {authority ? "Return to authority sign-in" : "Return to citizen sign-in"}
          </TextLink>
        </>
      )}
    </nav>
  );
}
