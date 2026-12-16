import { Article } from "@/features/publication/article";
import { publicMetadata } from "@/features/publication/metadata";
export const metadata = publicMetadata("accessibility");
export default function Page() {
  return <Article name="accessibility" />;
}
