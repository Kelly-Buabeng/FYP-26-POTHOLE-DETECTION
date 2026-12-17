import { EntryPage, entryMetadata } from "@/features/authentication/entry-page";
export const metadata = entryMetadata("sign-in");
export default function Page() {
  return <EntryPage step="sign-in" />;
}
