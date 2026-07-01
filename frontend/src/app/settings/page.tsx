"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useTheme } from "next-themes";
import { DashboardLayout } from "@/components/layout/dashboard-layout";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/contexts/auth-context";
import { userApi, authApi } from "@/lib/services";
import { getErrorMessage } from "@/lib/api";
import { useToast } from "@/hooks/use-toast";

const profileSchema = z.object({
  full_name: z.string().min(2),
  bio: z.string().optional(),
});

const passwordSchema = z.object({
  current_password: z.string().min(8),
  new_password: z.string().min(8),
});

export default function SettingsPage() {
  const { user, refreshUser } = useAuth();
  const { theme, setTheme } = useTheme();
  const { toast } = useToast();
  const [loading, setLoading] = useState(false);
  const [notifications, setNotifications] = useState(user?.notifications_enabled ?? true);

  const profileForm = useForm({
    resolver: zodResolver(profileSchema),
    defaultValues: { full_name: user?.full_name || "", bio: user?.bio || "" },
  });

  const passwordForm = useForm<z.infer<typeof passwordSchema>>({
    resolver: zodResolver(passwordSchema),
  });

  const saveProfile = async (data: z.infer<typeof profileSchema>) => {
    setLoading(true);
    try {
      await userApi.updateProfile({ ...data, notifications_enabled: notifications });
      await refreshUser();
      toast({ title: "Profile updated" });
    } catch (err) {
      toast({ title: "Error", description: getErrorMessage(err), variant: "destructive" });
    } finally {
      setLoading(false);
    }
  };

  const changePassword = async (data: z.infer<typeof passwordSchema>) => {
    try {
      await userApi.changePassword(data);
      passwordForm.reset();
      toast({ title: "Password changed" });
    } catch (err) {
      toast({ title: "Error", description: getErrorMessage(err), variant: "destructive" });
    }
  };

  const toggleDarkMode = async () => {
    const newTheme = theme === "dark" ? "light" : "dark";
    setTheme(newTheme);
    try {
      await userApi.updateProfile({ dark_mode: newTheme === "dark" });
      await refreshUser();
    } catch {
      // Theme still toggled locally
    }
  };

  const resendVerification = async () => {
    try {
      await authApi.resendVerification();
      toast({ title: "Verification email sent" });
    } catch (err) {
      toast({ title: "Error", description: getErrorMessage(err), variant: "destructive" });
    }
  };

  return (
    <DashboardLayout title="Settings" subtitle="Manage your account preferences">
      <main className="flex-1 p-4 lg:p-8 max-w-2xl space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Profile</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={profileForm.handleSubmit(saveProfile)} className="space-y-4">
              <div className="space-y-2">
                <Label>Full Name</Label>
                <Input {...profileForm.register("full_name")} />
              </div>
              <div className="space-y-2">
                <Label>Bio</Label>
                <textarea
                  {...profileForm.register("bio")}
                  rows={3}
                  className="flex w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                />
              </div>
              <div className="space-y-2">
                <Label>Email</Label>
                <Input value={user?.email || ""} disabled />
                {!user?.is_verified && (
                  <Button type="button" variant="outline" size="sm" onClick={resendVerification}>
                    Resend verification email
                  </Button>
                )}
              </div>
              <Button type="submit" disabled={loading}>Save Profile</Button>
            </form>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Change Password</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={passwordForm.handleSubmit(changePassword)} className="space-y-4">
              <div className="space-y-2">
                <Label>Current Password</Label>
                <Input type="password" {...passwordForm.register("current_password")} />
              </div>
              <div className="space-y-2">
                <Label>New Password</Label>
                <Input type="password" {...passwordForm.register("new_password")} />
              </div>
              <Button type="submit">Update Password</Button>
            </form>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Preferences</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium">Dark Mode</p>
                <p className="text-sm text-muted-foreground">Toggle dark/light theme</p>
              </div>
              <Button variant="outline" onClick={toggleDarkMode}>
                {theme === "dark" ? "Switch to Light" : "Switch to Dark"}
              </Button>
            </div>
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium">Notifications</p>
                <p className="text-sm text-muted-foreground">Receive analysis completion alerts</p>
              </div>
              <Button
                variant={notifications ? "default" : "outline"}
                onClick={() => setNotifications(!notifications)}
              >
                {notifications ? "Enabled" : "Disabled"}
              </Button>
            </div>
          </CardContent>
        </Card>
      </main>
    </DashboardLayout>
  );
}
