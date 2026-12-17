import { Article } from "@/features/publication/article";
import { publicMetadata } from "@/features/publication/metadata";
export const metadata = publicMetadata("how-it-works");
export default function Page() {
  return <Article name="how-it-works" />;
}
