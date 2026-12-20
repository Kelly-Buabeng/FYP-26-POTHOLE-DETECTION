import { mockMode } from "@/config/environment";
export const metadata = { title: "Incident · Roadwatch Ghana" };
export default async function Page() {
  if (process.env.NODE_ENV === "development" && mockMode) {
    const { default: View } = await import("@/features/citizen/incident");
    return <View />;
  }
  return null;
}
