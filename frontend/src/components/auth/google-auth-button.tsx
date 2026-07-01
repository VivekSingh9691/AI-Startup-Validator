"use client";

import { GoogleLogin, CredentialResponse } from "@react-oauth/google";
import { authApi } from "@/lib/services";
import { useAuth } from "@/contexts/auth-context";
import { useRouter } from "next/navigation";
import { useToast } from "@/hooks/use-toast";
import { getErrorMessage } from "@/lib/api";

export function GoogleAuthButton() {
  const { refreshUser } = useAuth();
  const router = useRouter();
  const { toast } = useToast();

  const handleSuccess = async (response: CredentialResponse) => {
    if (!response.credential) {
      toast({ title: "Google sign-in failed", variant: "destructive" });
      return;
    }
    try {
      const { data } = await authApi.googleLogin(response.credential);
      localStorage.setItem("access_token", data.access_token);
      localStorage.setItem("refresh_token", data.refresh_token);
      await refreshUser();
      router.push("/dashboard");
    } catch (err) {
      toast({ title: "Google sign-in failed", description: getErrorMessage(err), variant: "destructive" });
    }
  };

  if (!process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID) {
    return null;
  }

  return (
    <div className="flex justify-center">
      <GoogleLogin
        onSuccess={handleSuccess}
        onError={() => toast({ title: "Google sign-in failed", variant: "destructive" })}
        theme="outline"
        size="large"
        text="continue_with"
        shape="rectangular"
      />
    </div>
  );
}
