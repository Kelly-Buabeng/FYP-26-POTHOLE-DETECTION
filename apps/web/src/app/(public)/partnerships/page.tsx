import { Article } from "@/features/publication/article";
import { publicMetadata } from "@/features/publication/metadata";
export const metadata = publicMetadata("partnerships");
export default function Page() {
  return <Article name="partnerships" />;
}
