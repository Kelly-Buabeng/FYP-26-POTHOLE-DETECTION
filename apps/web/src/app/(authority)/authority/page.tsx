import { AccessBoundary } from "@/features/authentication/access-boundary";
export default async function AuthorityPage() {
  if (process.env.NODE_ENV !== "development" || process.env.NEXT_PUBLIC_ENABLE_MOCKS !== "true")
    return null;
  const { Workspace } = await import("@/features/authority/workspace");
  return (
    <AccessBoundary audience="authority">
      <Workspace />
    </AccessBoundary>
  );
}
