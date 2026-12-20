import { notFound } from "next/navigation";
export default async function DesignSystem() {
  if (process.env.NODE_ENV === "development") {
    const { Catalogue } = await import("./catalogue");
    return <Catalogue />;
  }
  notFound();
}
