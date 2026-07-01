import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { ThemeProvider } from "@/components/theme-provider";
import { QueryProvider } from "@/contexts/query-provider";
import { AuthProvider } from "@/contexts/auth-context";
import { ToastContextProvider } from "@/hooks/use-toast";
import { AppProviders } from "@/components/providers";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "AI Startup Validator",
  description: "Validate your startup idea with AI-powered analysis",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={inter.className}>
        <ThemeProvider>
          <QueryProvider>
            <AppProviders>
              <AuthProvider>
                <ToastContextProvider>{children}</ToastContextProvider>
              </AuthProvider>
            </AppProviders>
          </QueryProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}
