import { EntryPage, entryMetadata } from "@/features/authentication/entry-page";
export const metadata = entryMetadata("invitation");
export default function Page() {
  return <EntryPage step="invitation" />;
}
