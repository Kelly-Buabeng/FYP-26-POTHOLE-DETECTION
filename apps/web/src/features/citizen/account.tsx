"use client";
import { useState } from "react";
import { Button, TextLink, Input, Choice, Select } from "@/components/ui/controls";
import { Confirm } from "@/components/ui/overlays";
import { Appearance } from "@/components/appearance";
import { useFoundation } from "@/components/providers";
import { useCitizen } from "./area";
import { places, topics, type Preferences } from "./service";
import { date } from "./common";
export default function Account() {
  const w = useCitizen(),
    { store } = useFoundation();
  const { prefs: p, reports } = w.data;
  const [name, setName] = useState(p.name),
    [note, notify] = useState("");
  function patch(changes: Partial<Preferences>) {
    if (
      w.change("citizen_account.manage", (d) => {
        Object.assign(d.prefs, changes);
      })
    )
      notify("Saved for this simulation.");
  }
  function request(operation: string) {
    w.change(operation === "Export" ? "personal_data.export" : "citizen_account.delete", (d) => {
      if (!d.prefs.requests.includes(operation)) d.prefs.requests.push(operation);
    });
  }
  return (
    <div className="rw-stack">
      <h1>Account</h1>
      <p>Preview identity · {p.name} · Changes last until this page is reloaded.</p>
      <div className="cw-columns">
        <div>
          <form
            className="cw-section rw-stack"
            onSubmit={(e) => {
              e.preventDefault();
              if (name.trim()) patch({ name: name.trim() });
            }}
          >
            <h2>Profile</h2>
            <label>
              Display name
              <Input value={name} onChange={(e) => setName(e.target.value)} />
            </label>
            <small>Use a fictional name. This does not change sign-in details.</small>
            <Button disabled={!name.trim() || name.trim() === p.name} type="submit">
              Save profile
            </Button>
            {note && <p role="status">{note}</p>}
          </form>
          <section className="cw-section rw-stack">
            <div className="rw-between">
              <h2>Appearance</h2>
              <Appearance />
            </div>
            <Choice
              label="Larger text"
              checked={p.large}
              onChange={() => patch({ large: !p.large })}
            />
            <Choice
              label="Reduce motion"
              checked={p.reduce}
              onChange={() => patch({ reduce: !p.reduce })}
            />
            <label>
              Language
              <Select defaultValue="en-GH">
                <option value="en-GH">English (Ghana)</option>
              </Select>
            </label>
            <small>
              Additional Ghanaian languages are planned. System motion preferences also apply.
            </small>
          </section>
          <section id="alerts" className="cw-section rw-stack">
            <h2>Notification preferences</h2>
            <p>
              Choose which future updates appear in your simulated inbox. Existing messages stay
              available.
            </p>
            {topics.map((topic) => (
              <Choice
                key={topic}
                label={topic}
                checked={p.topics.includes(topic)}
                onChange={() =>
                  w.change("citizen_notifications.manage", (d) => {
                    d.prefs.topics = p.topics.includes(topic)
                      ? p.topics.filter((t) => t !== topic)
                      : [...p.topics, topic];
                  })
                }
              />
            ))}
            <TextLink href="/citizen/notifications">View notifications</TextLink>
          </section>
          <section className="cw-section rw-stack">
            <h2>Data and privacy</h2>
            <Choice
              label="Start Explore in list mode to save data"
              checked={p.saveData}
              onChange={() => patch({ saveData: !p.saveData })}
            />
            <Choice
              label="Offer device location when reporting"
              checked={p.location}
              onChange={() => patch({ location: !p.location })}
            />
            <small>
              Device permission is requested only when you ask. Revoke access in browser settings.
              Existing coordinates stay in submitted reports.
            </small>
            <Choice
              label="Hide contribution history on this screen"
              checked={p.private}
              onChange={() => patch({ private: !p.private })}
            />
            <Choice
              label="Allow local drafts and offline queuing"
              checked={p.local}
              onChange={() => patch({ local: !p.local })}
            />
            <small>
              Storage {w.storage ? "available" : "unavailable"}. Disabling saving keeps existing
              drafts. Sign-out clears local items.
            </small>
            <TextLink href="/citizen/reports#device">Review {w.items.length} local items</TextLink>
            <TextLink href="/privacy">Draft privacy notice</TextLink>
          </section>
          <section className="cw-section rw-stack">
            <h2>Security and sessions</h2>
            <p>
              This tab · simulated session. Other devices and optional MFA cannot be managed until
              identity services are connected.
            </p>
            <TextLink href="/auth/recovery">Password recovery</TextLink>
            {(["Export", "Deletion"] as const).map((kind) =>
              p.requests.includes(kind) ? (
                <p key={kind} role="status">
                  {kind} request pending · simulation only. No account or data changed.
                </p>
              ) : (
                <Confirm
                  key={kind}
                  trigger={
                    <Button variant={kind === "Deletion" ? "danger" : "outline"}>
                      Request {kind.toLowerCase()}
                    </Button>
                  }
                  title={"Request " + kind.toLowerCase() + "?"}
                  description={
                    kind === "Deletion"
                      ? "This records a simulated request. No account will be deleted. Final retention, consequences and identity checks require approval."
                      : "This simulates a personal export request. No file is produced. Secure delivery requires identity checks."
                  }
                  action="Record request"
                  onConfirm={() => request(kind)}
                />
              ),
            )}
            <Confirm
              trigger={<Button>Sign out</Button>}
              title="Sign out of this session?"
              description={
                "This clears " +
                w.items.length +
                " local drafts and pending submissions for this account. Review unsent work first."
              }
              action="Sign out now"
              onConfirm={() => void store.getState().end()}
            />
          </section>
        </div>
        <aside className="cw-aside rw-stack">
          <h2>Saved locations</h2>
          {!p.saved.length && <p>No saved areas.</p>}
          {p.saved.map((area) => (
            <div className="rw-between" key={area}>
              <TextLink href={"/citizen/explore?area=" + encodeURIComponent(area)}>{area}</TextLink>
              <Button
                variant="outline"
                onClick={() => patch({ saved: p.saved.filter((v) => v !== area) })}
              >
                Remove {area}
              </Button>
            </div>
          ))}
          <TextLink href="/citizen/explore">Manage areas in Explore</TextLink>
          <h2>Following</h2>
          {!p.following.length && <p>No followed incidents.</p>}
          {places
            .filter((place) => p.following.includes(place.id))
            .map((place) => (
              <TextLink key={place.id} href={"/citizen/explore/incidents/" + place.id}>
                {place.title} · {place.road}
              </TextLink>
            ))}
          {!p.private && (
            <>
              <h2>Contributions</h2>
              {reports.map((r) => (
                <TextLink key={r.id} href={"/citizen/reports/" + r.id}>
                  {r.reference} · {date(r.submitted)} ·{" "}
                  {r.observation.decision === "confirm" ? "Confirmation" : "Observation"}
                </TextLink>
              ))}
              <small>Contributions do not confer additional privileges.</small>
            </>
          )}
          <h2>Help and support</h2>
          <TextLink href="/help">Reporting and safety guidance</TextLink>
          <TextLink href="/contact">General enquiries</TextLink>
          <TextLink href="/accessibility">Accessibility information</TextLink>
        </aside>
      </div>
    </div>
  );
}
