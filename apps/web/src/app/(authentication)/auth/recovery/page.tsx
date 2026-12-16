import { EntryPage, entryMetadata } from "@/features/authentication/entry-page";
export const metadata = entryMetadata("recovery");
export default function Page() {
  return <EntryPage step="recovery" />;
}
