import { EntryPage, entryMetadata } from "@/features/authentication/entry-page";
export const metadata = entryMetadata("verify-email");
export default function Page() {
  return <EntryPage step="verify-email" />;
}
