import { Article } from "@/features/publication/article";
import { publicMetadata } from "@/features/publication/metadata";
export const metadata = publicMetadata("privacy");
export default function Page() {
  return <Article name="privacy" />;
}
