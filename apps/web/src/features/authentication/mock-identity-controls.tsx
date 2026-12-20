"use client";
import { Button, Select } from "@/components/ui/controls";

import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useTranslations } from "next-intl";
import { useFoundation } from "@/components/providers";
import { personas, resolvePersona } from "@/mocks/fixtures";
import { mockMode } from "@/config/environment";
const schema = z.object({
  persona: z.enum([
    "citizen",
    "officer",
    "inspector",
    "contractor",
    "administrator",
    "superAdmin",
    "coordinator",
    "surveyor",
    "planner",
    "crew",
    "supervisor",
    "manager",
    "reviewer",
    "lead",
    "region",
    "national",
    "auditor",
    "platform",
    "governor",
    "approver",
    "controller",
    "receiver",
    "lender",
    "custodian",
    "technical",
    "portfolio",
    "scrutiny",
  ]),
});
export default function MockIdentityControls() {
  const t = useTranslations("Common");
  const { store, mocksReady, mockStatus } = useFoundation();
  const router = useRouter();
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<z.infer<typeof schema>>({ resolver: zodResolver(schema) });
  if (!mockMode) return null;
  async function activate(values: z.infer<typeof schema>) {
    if (!(await store.getState().end())) return;
    const next = resolvePersona(values.persona);
    store.getState().replace(next);
    router.push(next?.audience === "citizen" ? "/citizen" : "/authority");
  }
  return (
    <section className="rw-stack rw-inset" aria-label={t("selection")}>
      <p>{t("synthetic")}</p>
      {mockStatus !== "ready" && (
        <p role="status">{t(mockStatus === "failed" ? "failed" : "loading")}</p>
      )}
      <form className="rw-stack" onSubmit={handleSubmit(activate)} noValidate>
        <label htmlFor="persona">{t("selection")}</label>
        <Select
          defaultValue="citizen"
          id="persona"
          {...register("persona")}
          aria-invalid={!!errors.persona}
          aria-describedby={errors.persona ? "persona-error" : undefined}
        >
          {Object.entries(personas).map(([id, p]) => (
            <option key={id} value={id}>
              {p.identity.displayName} — {p.identity.roles.join(", ")}
            </option>
          ))}
        </Select>
        {errors.persona && (
          <p id="persona-error" role="alert">
            {t("deniedDetail")}
          </p>
        )}
        <Button disabled={!mocksReady || isSubmitting} type="submit">
          {t("activate")}
        </Button>
      </form>
    </section>
  );
}
