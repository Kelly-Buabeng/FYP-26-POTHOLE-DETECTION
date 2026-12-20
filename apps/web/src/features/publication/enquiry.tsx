"use client";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Button, Field, Input, Select, Textarea } from "@/components/ui/controls";
import { useFoundation } from "@/components/providers";
import { simulate } from "@/mocks/entry-client";
const schema = z.object({
  email: z
    .email("Enter an email address.")
    .refine((v) => v.endsWith("@example.test"), "Use a fictional address ending in @example.test."),
  topic: z.enum(["General", "Partnerships", "Accessibility"]),
  message: z.string().trim().min(1, "Describe your enquiry."),
});
export function Enquiry() {
  const { mocksReady, mockStatus } = useFoundation();
  const {
    register,
    handleSubmit,
    reset,
    setError,
    formState: { errors, isSubmitting, isSubmitSuccessful },
  } = useForm<z.infer<typeof schema>>({ resolver: zodResolver(schema) });
  if (isSubmitSuccessful)
    return (
      <section className="rw-stack" role="status">
        <h2>Preview complete</h2>
        <p>Your enquiry passed the simulation. Nothing was sent or saved.</p>
        <Button onClick={() => reset()}>Start another enquiry</Button>
      </section>
    );
  return (
    <form
      method="post"
      className="rw-stack"
      noValidate
      onSubmit={handleSubmit(async (values) => {
        try {
          if (
            (await simulate(
              "enquiry",
              values.email === "error@example.test" ? "error" : "normal",
            )) !== "accepted"
          )
            throw Error();
        } catch {
          setError("root", {
            message: "The simulation failed. Your message is still here. Try again.",
          });
        }
      })}
    >
      <p>Development preview only. Use fictional details. Nothing will be delivered.</p>
      <Field id="topic" label="Topic">
        {(props) => (
          <Select {...props} {...register("topic")}>
            <option>General</option>
            <option>Partnerships</option>
            <option>Accessibility</option>
          </Select>
        )}
      </Field>
      <Field
        id="contact-email"
        label="Email address"
        hint="Use a name followed by @example.test."
        error={errors.email?.message}
      >
        {(props) => <Input {...props} {...register("email")} type="email" autoComplete="off" />}
      </Field>
      <Field id="message" label="Message" error={errors.message?.message}>
        {(props) => <Textarea {...props} {...register("message")} rows={5} />}
      </Field>
      {errors.root && <p role="alert">{errors.root.message}</p>}
      {!mocksReady && (
        <p role="status">
          {mockStatus === "failed" ? "Preview unavailable. Reload to retry." : "Preparing preview…"}
        </p>
      )}
      <Button type="submit" loading={isSubmitting} disabled={!mocksReady}>
        Simulate enquiry
      </Button>
    </form>
  );
}
