"use client";

import { Suspense, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";
import { Sparkles, CheckCircle2, XCircle, Loader2 } from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { authApi } from "@/lib/services";
import { getErrorMessage } from "@/lib/api";

function VerifyEmailContent() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const token = searchParams.get("token");
  const [status, setStatus] = useState<"loading" | "success" | "error">("loading");
  const [message, setMessage] = useState("");

  useEffect(() => {
    if (!token) {
      setStatus("error");
      setMessage("Missing verification token.");
      return;
    }

    authApi
      .verifyEmail(token)
      .then((res) => {
        setStatus("success");
        setMessage(res.data.message);
      })
      .catch((err) => {
        setStatus("error");
        setMessage(getErrorMessage(err));
      });
  }, [token]);

  return (
    <Card className="w-full max-w-md">
      <CardHeader className="text-center">
        <div className="flex justify-center mb-2">
          {status === "loading" && <Loader2 className="h-8 w-8 animate-spin text-primary" aria-hidden />}
          {status === "success" && <CheckCircle2 className="h-8 w-8 text-emerald-500" aria-hidden />}
          {status === "error" && <XCircle className="h-8 w-8 text-destructive" aria-hidden />}
        </div>
        <CardTitle>
          {status === "loading" && "Verifying email..."}
          {status === "success" && "Email verified"}
          {status === "error" && "Verification failed"}
        </CardTitle>
        <CardDescription>{message}</CardDescription>
      </CardHeader>
      <CardContent className="flex justify-center gap-3">
        {status === "success" && (
          <Button onClick={() => router.push("/dashboard")}>Go to Dashboard</Button>
        )}
        {status === "error" && (
          <Link href="/login">
            <Button variant="outline">Back to Login</Button>
          </Link>
        )}
      </CardContent>
    </Card>
  );
}

export default function VerifyEmailPage() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-4 bg-muted/30">
      <div className="flex items-center gap-2 mb-6 font-bold text-lg">
        <Sparkles className="h-6 w-6 text-primary" aria-hidden />
        AI Startup Validator
      </div>
      <Suspense fallback={<Loader2 className="h-8 w-8 animate-spin text-primary" aria-label="Loading" />}>
        <VerifyEmailContent />
      </Suspense>
    </div>
  );
}
