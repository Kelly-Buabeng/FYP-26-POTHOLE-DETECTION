"use client";
import { useMemo, useState, type ReactNode } from "react";
import {
  createSortedRowModel,
  rowSortingFeature,
  sortFn_alphanumeric,
  tableFeatures,
  useTable,
} from "@tanstack/react-table";
import { ArrowUpDown, ArrowDown, ArrowUp } from "lucide-react";
import { SearchInput, Button } from "../ui/controls";
import { Notice } from "../ui/feedback";
import { Pagination } from "./layout";
const features = tableFeatures({
  rowSortingFeature,
  sortedRowModel: createSortedRowModel(),
  sortFns: { alphanumeric: sortFn_alphanumeric },
});
export type RecordColumn<T> = {
  id: string;
  label: string;
  value: (row: T) => string | number;
  sortValue?: (row: T) => string | number;
  cell?: (row: T) => ReactNode;
};
export function FilterBar({
  query,
  onSearch,
  children,
}: {
  query: string;
  onSearch: (s: string) => void;
  children?: ReactNode;
}) {
  return (
    <div className="rw-between">
      <SearchInput
        aria-label="Search records"
        placeholder="Search records"
        value={query}
        onChange={(e) => onSearch(e.target.value)}
      />
      {children}
    </div>
  );
}
export function Records<T extends { id: string }>({
  label,
  rows,
  columns,
  selected,
  onSelect,
  pageSize = 10,
  filters,
}: {
  label: string;
  rows: T[];
  columns: RecordColumn<T>[];
  selected?: string;
  onSelect?: (row: T) => void;
  pageSize?: number;
  filters?: ReactNode;
}) {
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(1);
  const data = useMemo(
    () =>
      rows.filter((row) =>
        columns.some((c) =>
          String(c.value(row)).toLowerCase().includes(query.trim().toLowerCase()),
        ),
      ),
    [rows, columns, query],
  );
  const defs = useMemo(
    () =>
      columns.map((c) => ({
        id: c.id,
        accessorFn: c.sortValue ?? c.value,
        sortFn: "alphanumeric" as const,
      })),
    [columns],
  );
  const table = useTable({ features, columns: defs, data, getRowId: (r) => r.id });
  const size = Math.max(1, pageSize);
  const pages = Math.max(1, Math.ceil(data.length / size)),
    current = Math.min(page, pages);
  const visible = table.getRowModel().rows.slice((current - 1) * size, current * size);
  return (
    <div className="rw-stack">
      <FilterBar
        query={query}
        onSearch={(value) => {
          setQuery(value);
          setPage(1);
        }}
      >
        {filters}
      </FilterBar>
      <small role="status">{data.length} matching records</small>
      {data.length ? (
        <>
          <div className="rw-table-wrap">
            <table className="rw-table">
              <caption className="sr-only">{label}</caption>
              <thead>
                <tr>
                  {columns.map((c) => {
                    const col = table.getColumn(c.id)!;
                    const direction = col.getIsSorted();
                    const Icon =
                      direction === "desc"
                        ? ArrowDown
                        : direction === "asc"
                          ? ArrowUp
                          : ArrowUpDown;
                    return (
                      <th
                        key={c.id}
                        scope="col"
                        aria-sort={
                          direction === "desc" ? "descending" : direction ? "ascending" : undefined
                        }
                      >
                        <button
                          type="button"
                          onClick={() => {
                            col.toggleSorting(direction === "asc");
                            setPage(1);
                          }}
                        >
                          {c.label}
                          <Icon size={14} aria-hidden />
                        </button>
                      </th>
                    );
                  })}
                </tr>
              </thead>
              <tbody>
                {visible.map(({ original: r }) => (
                  <tr key={r.id} data-selected={selected === r.id}>
                    {columns.map((c, i) => {
                      const value = c.cell?.(r) ?? c.value(r);
                      return (
                        <td key={c.id}>
                          <span className="rw-cell-label" aria-hidden>
                            {c.label}
                          </span>
                          {i === 0 && onSelect ? (
                            <Button
                              variant="quiet"
                              aria-pressed={r.id === selected}
                              onClick={() => onSelect(r)}
                            >
                              {value}
                            </Button>
                          ) : (
                            <div>{value}</div>
                          )}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {pages > 1 && <Pagination page={current} pages={pages} onChange={setPage} />}
        </>
      ) : (
        <Notice state="empty">Change your search or filters.</Notice>
      )}
    </div>
  );
}
