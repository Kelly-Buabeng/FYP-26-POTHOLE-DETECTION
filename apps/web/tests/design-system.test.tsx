// @vitest-environment jsdom
import { test, expect, vi } from "vitest";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { Button, Field, Input } from "@/components/ui/controls";
import { Confirm, Panel } from "@/components/ui/overlays";
import { Combobox } from "@/components/ui/combobox";
import { Metric, Chart } from "@/components/patterns/analytics";
import { Records } from "@/components/patterns/records";
import { Submission, EvidenceInput } from "@/features/reporting/controls";
import { categoryIds } from "@/features/reporting/taxonomy";
import { CategoryIcon, categoryPaths } from "@/features/reporting/category-icon";
import { Wordmark } from "@/components/brand";

test("approved brand and one distinct, accessible path per stable category", () => {
  expect(Object.keys(categoryPaths)).toEqual(categoryIds);
  expect(new Set(Object.values(categoryPaths)).size).toBe(22);
  render(
    <>
      <Wordmark />
      {categoryIds.map((id) => (
        <CategoryIcon id={id} label={id} key={id} />
      ))}
      <CategoryIcon id="RW01" />
    </>,
  );
  expect(screen.getByText("Ghana")).toBeVisible();
  expect(screen.getAllByRole("img")).toHaveLength(22);
  expect(screen.getByRole("img", { name: "RW22" })).toHaveAttribute("viewBox", "0 0 24 24");
});
test("busy actions cannot repeat and invalid inputs describe recovery", async () => {
  const act = vi.fn();
  render(
    <>
      <Button variant="outline" loading onClick={act}>
        Send
      </Button>
      <Field id="road" label="Road" hint="Enter manually" error="Road required">
        {(p) => <Input {...p} />}
      </Field>
    </>,
  );
  const button = screen.getByRole("button", { name: "Send" });
  expect(button).toBeDisabled();
  await userEvent.click(button);
  expect(act).not.toHaveBeenCalled();
  expect(screen.getByLabelText("Road")).toHaveAccessibleDescription("Enter manually Road required");
});
test("keyboard combo filters options, commits and dismisses", async () => {
  const change = vi.fn(),
    user = userEvent.setup();
  render(
    <Combobox
      label="Issue"
      value={null}
      options={[
        { id: "01", label: "Road" },
        { id: "02", label: "Gravel" },
      ]}
      onChange={change}
    />,
  );
  await user.tab();
  await user.keyboard("{ArrowDown}{ArrowDown}{Enter}");
  expect(change).toHaveBeenCalledWith("02");
  await user.keyboard("grav");
  expect(screen.getAllByRole("option")).toHaveLength(1);
  await user.keyboard("{Escape}");
  expect(screen.queryByRole("listbox")).toBeNull();
});
test.each(["drawer", "sheet", "dialog"] as const)(
  "%s traps focus and restores the trigger",
  async (kind) => {
    const user = userEvent.setup();
    render(
      <Panel kind={kind} title="Options" description="Adjust" trigger={<Button>Open</Button>}>
        <Input aria-label="Name" />
      </Panel>,
    );
    const trigger = screen.getByText("Open");
    await user.click(trigger);
    const dialog = await screen.findByRole("dialog", { name: "Options" });
    await user.tab();
    expect(dialog.contains(document.activeElement)).toBe(true);
    await user.keyboard("{Escape}");
    expect(trigger).toHaveFocus();
  },
);
test("destructive dialog defaults to cancellation", async () => {
  const act = vi.fn();
  render(
    <Confirm
      trigger={<Button>Delete</Button>}
      title="Delete?"
      description="Permanent"
      action="Proceed"
      onConfirm={act}
    />,
  );
  await userEvent.click(screen.getByText("Delete"));
  expect(screen.getByText("Cancel")).toHaveFocus();
  await userEvent.keyboard("{Enter}");
  expect(act).not.toHaveBeenCalled();
});
test("local, offline and conflict states cannot show a server receipt", () => {
  const result = render(<Submission sync={{ state: "local-draft" }} />);
  for (const sync of [
    { state: "local-draft" },
    { state: "queued" },
    { state: "synchronizing" },
    { state: "conflict", serverVersion: 1 },
    { state: "failed", reason: "private diagnostics" },
  ] as const) {
    result.rerender(<Submission sync={sync} />);
    expect(screen.queryByText(/Report received|private diagnostics/)).toBeNull();
  }
  result.rerender(
    <Submission
      sync={{ state: "accepted", acceptedAt: "2026-12-16T09:00:00Z", serverReference: "RP-10" }}
    />,
  );
  expect(screen.getByRole("status")).toHaveTextContent("RP-10");
});
test("file validation preserves the current selection on an oversized file", async () => {
  const change = vi.fn();
  render(<EvidenceInput file={null} maxBytes={2} onChange={change} />);
  await userEvent.upload(
    screen.getByLabelText(/Choose a photo/),
    new File(["abcd"], "demo.jpg", { type: "image/jpeg" }),
  );
  expect(change).not.toHaveBeenCalled();
  expect(screen.getByRole("alert")).toHaveTextContent("size limit");
});
test("record search, sort, selection and pagination retain row IDs", async () => {
  const user = userEvent.setup(),
    onSelect = vi.fn();
  const rows = [{ id: "B" }, { id: "A" }];
  render(
    <Records
      rows={rows}
      columns={[{ id: "key", label: "Code", value: (r) => r.id }]}
      label="Codes"
      pageSize={1}
      onSelect={onSelect}
    />,
  );
  await user.click(screen.getByRole("button", { name: "Code" }));
  const table = within(screen.getByRole("table"));
  await user.click(table.getByText("A"));
  expect(onSelect).toHaveBeenCalledWith(rows[1]);
  await user.click(screen.getByText("Next"));
  expect(table.getByText("B")).toBeVisible();
  await user.type(screen.getByRole("searchbox"), "missing");
  expect(screen.getByText("No results")).toBeVisible();
});
test("missing metrics, incomplete coverage and simulated values are explicit", () => {
  render(
    <>
      <Metric label="Count" value={null} unit="issues" scope="Today" />
      <Chart
        state="partial"
        title="Activity"
        meta={{ kind: "Simulated", source: "Local", period: "December", freshness: "09:00" }}
        legend={["Counts"]}
        alternative="Data"
      >
        Summary
      </Chart>
    </>,
  );
  expect(screen.getByText("—")).toBeVisible();
  expect(screen.getByText("Simulated")).toBeVisible();
  expect(screen.getByRole("status")).toHaveTextContent("Partial data");
});
