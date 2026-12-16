"use client";
import { useParams } from "next/navigation";
import { useState } from "react";
import { TextLink, Button, Input } from "@/components/ui/controls";
import { Notice } from "@/components/ui/feedback";
import { Details } from "@/components/patterns/details";
import { places, countFor, alertFor, permitted } from "./service";
import { useCitizen } from "./area";
import { date, titleFor } from "./common";
export default function Incident() {
  const w = useCitizen(),
    { incidentId } = useParams();
  const [message, setMessage] = useState(""),
    [url, setUrl] = useState("");
  const p = places.find((p) => p.id === incidentId);
  if (!p)
    return (
      <Notice state="restricted">
        Issue unavailable. <TextLink href="/citizen/explore">Explore</TextLink>
      </Notice>
    );
  const follow = w.data.prefs.following.includes(p.id);
  async function share() {
    const link = location.origin + "/citizen/explore/incidents/" + p!.id;
    try {
      if (navigator.share) {
        await navigator.share({ url: link });
        setMessage("Sharing closed. Access still requires sign-in.");
      } else {
        await navigator.clipboard.writeText(link);
        setMessage("Protected link copied. Sign-in required.");
      }
    } catch {
      setUrl(link);
      setMessage("Copy the protected link manually. Sign-in required.");
    }
  }
  return (
    <div className="rw-stack">
      <TextLink href="/citizen/explore">Explore</TextLink>
      <h1>{p.title}</h1>
      <p>
        {p.road} · {p.area} · Updated {date(p.day)}
      </p>
      <div className="cw-columns">
        <Details
          items={{
            Category: titleFor(p.category),
            Status: p.stage,
            Severity: p.severity,
            Location: p.accuracy ? "Approximate · ±" + p.accuracy + " m" : "Accuracy unavailable",
            Maintenance: p.maintenance,
            Condition: p.condition,
            Evidence: "Withheld pending privacy checks",
            "Unique confirmations this simulation": countFor(p.id),
          }}
        />
        <aside className="cw-aside rw-stack">
          <h2>Keep track</h2>
          <Button
            onClick={() =>
              w.change("citizen_incidents.follow", (d) => {
                d.prefs.following = follow
                  ? d.prefs.following.filter((x) => x !== p.id)
                  : [...d.prefs.following, p.id];
                if (!follow)
                  alertFor(
                    d,
                    w.scope.ownerId,
                    "Followed incident",
                    p.title + " · " + p.stage,
                    "/citizen/explore/incidents/" + p.id,
                  );
              })
            }
          >
            {follow ? "Unfollow issue" : "Follow issue"}
          </Button>
          {permitted(w.session, "citizen_links.share") && (
            <Button variant="outline" onClick={share}>
              Share protected link
            </Button>
          )}
          {message && <p role="status">{message}</p>}
          {url && <Input readOnly aria-label="Protected link" value={url} />}
          <TextLink href="/citizen/report">Report an observation</TextLink>
        </aside>
      </div>
    </div>
  );
}
