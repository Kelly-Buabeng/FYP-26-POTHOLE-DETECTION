import { Field, Input } from "@/components/ui/controls";
import { PasswordInput } from "@/components/ui/password";
import { z } from "zod";
import type { UseFormReturn } from "react-hook-form";
import type { Step } from "./entry-page";
export function fieldsFor(step: Step) {
  const signIn = step === "sign-in" || step === "institution";
  const email =
    signIn || step === "register" || step === "recovery" || step === "institution-recovery";
  const password =
    signIn ||
    step === "register" ||
    step === "activate" ||
    step === "reset" ||
    step === "institution-reset";
  const code = !email && step !== "activate";
  return { email, password, code, signIn };
}
export function schemaFor(step: Step) {
  const { email, password, code } = fieldsFor(step);
  return z.object({
    email: email
      ? z
          .email("Enter a valid email address.")
          .refine(
            (v) => v.endsWith("@example.test"),
            "Use a fictional address ending in @example.test.",
          )
      : z.string().optional(),
    password: password
      ? z
          .string()
          .min(1, "Enter a test password.")
          .regex(/^preview-.+$/, "Start the test password with preview- and add a word.")
      : z.string().optional(),
    code: code
      ? z.string().regex(/^\d{6}$/, "Enter the six digits from the preview.")
      : z.string().optional(),
  });
}
export type Values = z.infer<ReturnType<typeof schemaFor>>;
export function EntryFields({ step, form }: { step: Step; form: UseFormReturn<Values> }) {
  const { email, password, code, signIn } = fieldsFor(step);
  const {
    register,
    formState: { errors },
  } = form;
  return (
    <>
      {email && (
        <Field
          id="email"
          label={step.startsWith("institution") ? "Institutional email" : "Email address"}
          error={errors.email?.message}
        >
          {(attrs) => (
            <Input
              {...attrs}
              {...register("email")}
              type="email"
              autoCapitalize="none"
              spellCheck={false}
              autoComplete="off"
            />
          )}
        </Field>
      )}
      {code && (
        <Field
          id="code"
          label={
            step === "invitation"
              ? "Invitation code"
              : step.endsWith("reset")
                ? "Recovery code"
                : "Verification code"
          }
          error={errors.code?.message}
        >
          {(attrs) => (
            <Input
              {...attrs}
              {...register("code")}
              type="text"
              inputMode="numeric"
              autoComplete="off"
              maxLength={6}
            />
          )}
        </Field>
      )}
      {password && (
        <Field
          id="password"
          label={signIn ? "Password" : "New password"}
          error={errors.password?.message}
        >
          {(attrs) => (
            <PasswordInput
              {...attrs}
              {...register("password")}
              autoComplete={signIn ? "off" : "new-password"}
            />
          )}
        </Field>
      )}
    </>
  );
}
