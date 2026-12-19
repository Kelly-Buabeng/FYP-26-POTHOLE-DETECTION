import { RoadPhoto } from "./road-photo";
import { Plus } from "lucide-react";
import copy from "../../../messages/public.en-GH.json";
import { NextLink } from "./frame";
import { mockMode } from "@/config/environment";
export async function Article({ name }: { name: Exclude<keyof typeof copy, "home"> }) {
  const page = copy[name];
  const contact = name === "contact";
  const Contact =
    contact && process.env.NODE_ENV === "development" && mockMode
      ? (await import("./enquiry")).Enquiry
      : null;
  return (
    <article className="story">
      <div className="story-intro">
        <h1>{page.title}</h1>
        <p>{page.description}</p>
        <RoadPhoto name={name} />
        {contact && <NextLink href="/auth/sign-in">Citizen sign-in</NextLink>}
      </div>
      <div className="story-body">
        {contact &&
          (Contact ? (
            <Contact />
          ) : (
            <section>
              <h2>Enquiries are unavailable</h2>
              <p>
                The delivery service is not connected. No message can be sent here yet. For guidance
                on accounts or reporting, visit Help and safety.
              </p>
            </section>
          ))}
        {page.sections.map(([label, body], i) =>
          name === "help" ? (
            <details key={label} open={i === 0}>
              <summary>
                {label}
                <Plus size={20} aria-hidden />
              </summary>
              <p>{body}</p>
            </details>
          ) : (
            <section key={label}>
              {name === "how-it-works" && <small>0{i + 1}</small>}
              <h2>{label}</h2>
              <p>{body}</p>
            </section>
          ),
        )}
        <div className="rw-actions">
          <NextLink href={"/" + page.next}>{copy[page.next as keyof typeof copy].title}</NextLink>
          {name === "help" && <NextLink href="/auth/recovery">Recover your account</NextLink>}
        </div>
      </div>
    </article>
  );
}
