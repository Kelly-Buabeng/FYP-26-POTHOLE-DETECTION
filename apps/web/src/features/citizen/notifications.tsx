"use client";
import { useState } from "react";
import { TextLink, Select, Button } from "@/components/ui/controls";
import { Notice } from "@/components/ui/feedback";
import { useCitizen } from "./area";
import { topics } from "./service";
import { date } from "./common";
export default function Notifications() {
  const {
    data: { alerts },
    change,
  } = useCitizen();
  const [filter, select] = useState("");
  const rows = alerts.filter(
    (a) => !filter || (filter === "Unread" ? !a.readAt : a.topic === filter),
  );
  return (
    <section className="rw-stack">
      <div className="rw-between">
        <h1>Notifications</h1>
        <TextLink href="/citizen/account#alerts">Notification preferences</TextLink>
      </div>
      <p>In-app simulation only. No push notifications or email are sent.</p>
      <Select
        aria-label="Notification filter"
        value={filter}
        onChange={(e) => select(e.target.value)}
      >
        <option value="">All notifications</option>
        <option>Unread</option>
        {topics.map((topic) => (
          <option key={topic}>{topic}</option>
        ))}
      </Select>
      {!rows.length && <Notice state="empty">No notifications in this view.</Notice>}
      {rows.map((a) => (
        <article key={a.id} className="cw-section rw-between">
          <div>
            <small>
              {date(a.createdAt)} · {a.topic} · {a.readAt ? "Read" : "Unread"}
            </small>
            <TextLink href={a.href}>{a.text}</TextLink>
          </div>
          <Button
            variant="outline"
            aria-label={(a.readAt ? "Mark unread" : "Mark read") + " · " + a.topic}
            onClick={() =>
              change("citizen_notifications.manage", (d) => {
                const item = d.alerts.find((n) => n.id === a.id);
                if (item) item.readAt = item.readAt ? null : new Date().toISOString();
              })
            }
          >
            {a.readAt ? "Mark unread" : "Mark read"}
          </Button>
        </article>
      ))}
    </section>
  );
}
