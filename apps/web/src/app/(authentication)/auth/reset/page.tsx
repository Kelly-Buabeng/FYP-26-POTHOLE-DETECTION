import { EntryPage, entryMetadata } from "@/features/authentication/entry-page";
export const metadata = entryMetadata("reset");
export default function Page() {
  return <EntryPage step="reset" />;
}
