import { redirect } from "next/navigation";
import { getSession } from "@/lib/auth/server";
import { AuthForm } from "@/features/auth/components/auth-form";

export default async function RegisterPage() {
  const session = await getSession();
  if (session) redirect(session.workspace.onboarding_completed_at ? "/dashboard" : "/onboarding");
  return <div className="mx-auto flex min-h-[calc(100vh-14rem)] w-full max-w-7xl items-center px-5 py-12"><AuthForm mode="register" /></div>;
}
