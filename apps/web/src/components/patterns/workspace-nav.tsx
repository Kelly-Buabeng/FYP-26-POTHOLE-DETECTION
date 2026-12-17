"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Home, Map, LayoutDashboard, Menu, UserRound } from "lucide-react";
import { useState } from "react";
import { useStore } from "zustand";
import { useTranslations } from "next-intl";
import { useFoundation } from "../providers";
import { NavItem, SidebarGroup } from "./layout";
import { Panel, Popout } from "../ui/overlays";
import { IconButton } from "../ui/controls";
import { canEnter } from "@/features/authentication/access-boundary";
import type { Audience } from "./shell";

function useSession(audience: Audience) {
  const { store, mocksReady } = useFoundation();
  const session = useStore(store, (s) => s.session);
  return mocksReady && canEnter(session, audience) ? session : null;
}
export function SessionControl({ audience }: { audience: Audience }) {
  const session = useSession(audience);
  if (!session) return null;
  return (
    <Popout
      label="Session details"
      trigger={
        <IconButton label="Account">
          <UserRound size={20} />
        </IconButton>
      }
    >
      <b>{session.identity.displayName}</b>
      <small>Development identity</small>
      {session.organizationId && <p>Organisation · {session.organizationId}</p>}
    </Popout>
  );
}
export function WorkspaceNav({ audience }: { audience: Audience }) {
  const session = useSession(audience);
  const path = usePathname();
  const [open, setOpen] = useState(false);
  const t = useTranslations("Common");
  if (!session) return null;
  if (audience === "citizen")
    return (
      <nav className="rw-dock" aria-label={t("citizen")}>
        <NavItem href="/citizen" current={path === "/citizen"}>
          <Home size={19} />
          Overview
        </NavItem>
        <NavItem href="/citizen/explore" current={path === "/citizen/explore"}>
          <Map size={19} />
          Explore
        </NavItem>
      </nav>
    );
  const items = (
    <SidebarGroup label="Workspace">
      <NavItem href="/authority" current={path === "/authority"}>
        <LayoutDashboard size={19} />
        Overview
      </NavItem>
      <Link className="rw-nav-item" href="/">
        {t("home")}
      </Link>
    </SidebarGroup>
  );
  return (
    <>
      <aside className="rw-rail">{items}</aside>
      <div className="rw-menu">
        <Panel
          kind="drawer"
          open={open}
          onOpenChange={setOpen}
          trigger={
            <IconButton label="Open navigation">
              <Menu />
            </IconButton>
          }
          title={t("authority")}
          description="Available destinations"
        >
          <div onClick={() => setOpen(false)}>{items}</div>
        </Panel>
      </div>
    </>
  );
}
