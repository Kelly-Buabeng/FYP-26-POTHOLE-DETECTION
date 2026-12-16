"use client";
import * as Dialog from "@radix-ui/react-dialog";
import * as Alert from "@radix-ui/react-alert-dialog";
import * as Popover from "@radix-ui/react-popover";
import * as Menu from "@radix-ui/react-dropdown-menu";
import * as Tooltip from "@radix-ui/react-tooltip";
import * as Tabs from "@radix-ui/react-tabs";
import { X } from "lucide-react";
import type { ReactElement, ReactNode } from "react";
import { Button, IconButton } from "./controls";
type Trigger = { trigger: ReactElement };
export function Panel({
  trigger,
  title,
  description,
  kind = "dialog",
  children,
  open,
  onOpenChange,
}: Trigger & {
  title: string;
  description: string;
  kind?: "dialog" | "drawer" | "sheet";
  children: ReactNode;
  open?: boolean;
  onOpenChange?: (open: boolean) => void;
}) {
  return (
    <Dialog.Root open={open} onOpenChange={onOpenChange}>
      <Dialog.Trigger asChild>{trigger}</Dialog.Trigger>
      <Dialog.Portal>
        <Dialog.Overlay className="rw-scrim" />
        <Dialog.Content className="rw-panel rw-stack" data-kind={kind}>
          <div className="rw-between">
            <Dialog.Title>{title}</Dialog.Title>
            <Dialog.Close asChild>
              <IconButton label="Close">
                <X size={18} />
              </IconButton>
            </Dialog.Close>
          </div>
          <Dialog.Description>{description}</Dialog.Description>
          {children}
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
export function Confirm({
  trigger,
  title,
  description,
  action,
  onConfirm,
}: Trigger & { title: string; description: string; action: string; onConfirm: () => void }) {
  return (
    <Alert.Root>
      <Alert.Trigger asChild>{trigger}</Alert.Trigger>
      <Alert.Portal>
        <Alert.Overlay className="rw-scrim" />
        <Alert.Content className="rw-panel rw-stack">
          <Alert.Title>{title}</Alert.Title>
          <Alert.Description>{description}</Alert.Description>
          <div className="rw-actions">
            <Alert.Cancel asChild>
              <Button variant="outline">Cancel</Button>
            </Alert.Cancel>
            <Alert.Action asChild>
              <Button variant="danger" onClick={onConfirm}>
                {action}
              </Button>
            </Alert.Action>
          </div>
        </Alert.Content>
      </Alert.Portal>
    </Alert.Root>
  );
}
export function Popout({
  trigger,
  label,
  children,
}: Trigger & { label: string; children: ReactNode }) {
  return (
    <Popover.Root>
      <Popover.Trigger asChild>{trigger}</Popover.Trigger>
      <Popover.Portal>
        <Popover.Content
          className="rw-popup rw-stack"
          aria-label={label}
          sideOffset={6}
          collisionPadding={12}
        >
          {children}
        </Popover.Content>
      </Popover.Portal>
    </Popover.Root>
  );
}
export function Hint({ trigger, text }: Trigger & { text: string }) {
  return (
    <Tooltip.Provider delayDuration={300}>
      <Tooltip.Root>
        <Tooltip.Trigger asChild>{trigger}</Tooltip.Trigger>
        <Tooltip.Portal>
          <Tooltip.Content className="rw-hint" sideOffset={6} collisionPadding={8}>
            {text}
          </Tooltip.Content>
        </Tooltip.Portal>
      </Tooltip.Root>
    </Tooltip.Provider>
  );
}
export function ActionMenu({
  trigger,
  label,
  items,
}: Trigger & {
  label: string;
  items: { label: string; disabled?: boolean; onSelect: () => void }[];
}) {
  return (
    <Menu.Root>
      <Menu.Trigger asChild>{trigger}</Menu.Trigger>
      <Menu.Portal>
        <Menu.Content aria-label={label} className="rw-popup" sideOffset={6} collisionPadding={10}>
          {items.map((item) => (
            <Menu.Item key={item.label} onSelect={item.onSelect} disabled={item.disabled}>
              {item.label}
            </Menu.Item>
          ))}
        </Menu.Content>
      </Menu.Portal>
    </Menu.Root>
  );
}
export function TabGroup({
  label,
  tabs,
}: {
  label: string;
  tabs: { title: string; body: ReactNode }[];
}) {
  return (
    <Tabs.Root defaultValue={tabs[0]?.title} activationMode="manual">
      <Tabs.List className="rw-tabs" aria-label={label}>
        {tabs.map((t) => (
          <Tabs.Trigger key={t.title} value={t.title}>
            {t.title}
          </Tabs.Trigger>
        ))}
      </Tabs.List>
      {tabs.map((t) => (
        <Tabs.Content key={t.title} value={t.title}>
          {t.body}
        </Tabs.Content>
      ))}
    </Tabs.Root>
  );
}
