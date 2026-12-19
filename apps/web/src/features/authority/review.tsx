import Link from "next/link";
import { pathFor, type Item } from "./domain";

// Illustrations only. No uploaded file or external media URL is loaded here.
function Frame({ caption, after, mask }: { caption: string; after?: boolean; mask?: boolean }) {
  return (
    <figure>
      <svg viewBox="0 0 240 134" aria-hidden="true">
        <path fill="#aeafa7" d="M0 0h240v134H0z" />
        <path fill="#52565a" d="M81 0h78l81 134H0Z" />
        <path stroke="#f6f6ee" strokeWidth="3" strokeDasharray="11 7" d="M119 0v134" />
        {after ? (
          <path fill="#363a40" d="M134 71h41l14 35h-54Z" />
        ) : (
          <path
            fill="#232629"
            stroke="#898477"
            strokeWidth="3"
            d="m132 83 17-12 24 8 9 12-9 13-22-4-16-6Z"
          />
        )}
        {mask !== undefined && (
          <>
            <rect x="65" y="32" width="50" height="30" rx="5" fill="#eee" />
            <rect x="71" y="36" width="38" height="10" fill="#363a40" />
            {mask ? (
              <rect x="73" y="49" width="34" height="10" fill="#222" />
            ) : (
              <text x="77" y="57" fill="#222" fontSize="9">
                DEMO
              </text>
            )}
          </>
        )}
      </svg>
      <figcaption>{caption}</figcaption>
    </figure>
  );
}
export function Review({ r, links }: { r: Item; links: Item[] }) {
  const repair = r.kind === "maintenance" && r.beforeProof;
  const evidence =
    r.kind === "verification" && r.evidenceStatus === "Masking reviewed" && !r.source && !!r.proof;
  return (
    <>
      {(repair || evidence) && (
        <section>
          <h2>{repair ? "Repair comparison" : "Masking review"}</h2>
          <div className="au-frames">
            {repair ? (
              <>
                <Frame caption={"Before · " + r.beforeProof} />
                {r.afterProof ? (
                  <Frame caption={"Completion · " + r.afterProof} after />
                ) : (
                  <p>Awaiting completion evidence</p>
                )}
              </>
            ) : (
              <>
                {r.originalReview ? (
                  <Frame caption="Original · masking purpose only" mask={false} />
                ) : (
                  <p>Original restricted</p>
                )}
                <Frame caption="Demonstration derivative" mask />
              </>
            )}
          </div>
          <small>
            {r.id} · v{r.version} · {r.day} · Synthetic illustrations. File provenance, processing
            and field validation pending.
          </small>
        </section>
      )}
      {r.kind === "assets" && (
        <section>
          <h2>Asset history</h2>
          {links
            .toSorted((a, b) => b.day.localeCompare(a.day))
            .map((v) => (
              <Link key={v.id} href={pathFor(v.kind, v.id)} className="au-row">
                <span>
                  {v.day} · {v.id}
                  <br />
                  {v.title}
                </span>
                <span>{v.state}</span>
              </Link>
            ))}
        </section>
      )}
      {!!r.logbook?.length && (
        <section>
          <h2>Register history</h2>
          <ol>
            {r.logbook.map((line, i) => (
              <li className="au-event" key={i}>
                {line}
              </li>
            ))}
          </ol>
        </section>
      )}
      {r.kind === "policies" && (
        <section>
          <h2>Activated versions</h2>
          {r.versions?.map((v) => (
            <p className="au-event" key={v.number}>
              <strong>
                v{v.number}
                {v.number === r.live ? " · Active in simulation" : ""}
              </strong>{" "}
              {v.category} {v.rule}
            </p>
          ))}
          {r.rollback && <p>Proposed restoration · v{r.rollback}</p>}
          <p>
            Candidate v{r.revision} · {r.note}
          </p>
          <small>
            Evaluation counts active cases matching the proposed scope. Free text never runs as code
            or institutional policy.
          </small>
        </section>
      )}
    </>
  );
}
