import { mockMode } from "@/config/environment";
export const metadata = { title: "Detail · Roadwatch Ghana" };
export default async function Page() {
  if (process.env.NODE_ENV === "development" && mockMode) {
    const { default: View } = await import("@/features/citizen/detail");
    return <View />;
  }
  return null;
}
