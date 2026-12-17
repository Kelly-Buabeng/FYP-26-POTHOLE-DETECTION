import { EntryPage, entryMetadata } from "@/features/authentication/entry-page";
export const metadata = entryMetadata("verify");
export default function Page() {
  return <EntryPage step="verify" />;
}
