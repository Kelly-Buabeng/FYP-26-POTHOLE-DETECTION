import { EntryPage, entryMetadata } from "@/features/authentication/entry-page";
export const metadata = entryMetadata("mfa");
export default function Page() {
  return <EntryPage step="mfa" />;
}
