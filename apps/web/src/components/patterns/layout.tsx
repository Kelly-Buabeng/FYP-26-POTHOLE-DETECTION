import Link from "next/link";
import { Bell, ChevronRight } from "lucide-react";
import type { ReactNode } from "react";
import { Button } from "../ui/controls";

export function PageHeader({
  title,
  detail,
  actions,
}: {
  title: string;
  detail?: ReactNode;
  actions?: ReactNode;
}) {
  return (
    <div className="rw-between">
      <div>
        <h1>{title}</h1>
        {detail && <p>{detail}</p>}
      </div>
      {actions}
    </div>
  );
}
export function ContextLayout({ children, panel }: { children: ReactNode; panel: ReactNode }) {
  return (
    <div className="rw-context">
      <div>{children}</div>
      <aside className="rw-inset">{panel}</aside>
    </div>
  );
}
export function Breadcrumbs({ items }: { items: { title: string; href?: string }[] }) {
  return (
    <nav aria-label="Breadcrumb">
      <ol className="rw-actions">
        {items.map(({ title, href }, i) => (
          <li className="rw-actions" key={title}>
            {i > 0 && <ChevronRight size={14} aria-hidden />}
            {href ? (
              <Link className="rw-link" href={href}>
                {title}
              </Link>
            ) : (
              <span aria-current="page">{title}</span>
            )}
          </li>
        ))}
      </ol>
    </nav>
  );
}
export function NavItem({
  href,
  children,
  current,
}: {
  href: string;
  children: ReactNode;
  current?: boolean;
}) {
  return (
    <Link className="rw-nav-item" href={href} aria-current={current ? "page" : undefined}>
      {children}
    </Link>
  );
}
export function SidebarGroup({ label, children }: { label: string; children: ReactNode }) {
  return (
    <nav className="rw-group" aria-label={label}>
      <small>{label}</small>
      {children}
    </nav>
  );
}
export function NotificationIndicator({ count }: { count: number }) {
  return (
    <span className="rw-actions">
      <Bell size={18} aria-hidden />
      <span className="sr-only">Unread notifications</span>
      {count}
    </span>
  );
}
export function Pagination({
  page,
  pages,
  onChange,
}: {
  page: number;
  pages: number;
  onChange: (page: number) => void;
}) {
  return (
    <nav aria-label="Pagination" className="rw-between">
      <Button variant="outline" disabled={page <= 1} onClick={() => onChange(page - 1)}>
        Previous
      </Button>
      <small>
        {page} / {pages}
      </small>
      <Button variant="outline" disabled={page >= pages} onClick={() => onChange(page + 1)}>
        Next
      </Button>
    </nav>
  );
}
