import { EntryPage, entryMetadata } from "@/features/authentication/entry-page";
export const metadata = entryMetadata("institution");
export default function Page() {
  return <EntryPage step="institution" />;
}
