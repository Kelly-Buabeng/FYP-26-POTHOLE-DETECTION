// @vitest-environment jsdom
import Link from "next/link";
import { test, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { NextIntlClientProvider } from "next-intl";
import messages from "../messages/en-GH.json";
import { FoundationProviders } from "@/components/providers";
import { AccessBoundary } from "@/features/authentication/access-boundary";
import { mocksAllowed } from "@/config/environment";
test("a guest receives a keyboard-accessible public fallback without protected children", async () => {
  const user = userEvent.setup();
  render(
    <NextIntlClientProvider locale="en-GH" timeZone="Africa/Accra" messages={messages}>
      <FoundationProviders>
        <Link href="/">Public information</Link>
        <AccessBoundary audience="citizen">
          <p>Private record</p>
        </AccessBoundary>
      </FoundationProviders>
    </NextIntlClientProvider>,
  );
  expect(screen.queryByText("Private record")).not.toBeInTheDocument();
  expect(screen.getByRole("heading")).toHaveTextContent("Access restricted");
  await user.tab();
  expect(screen.getByRole("link", { name: "Public information" })).toHaveFocus();
  await user.tab();
  expect(screen.getByRole("link", { name: "Access verification" })).toHaveFocus();
  expect(mocksAllowed("production", "true")).toBe(false);
  expect(mocksAllowed("development", undefined)).toBe(false);
});
