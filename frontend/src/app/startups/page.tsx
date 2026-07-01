"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { Plus, Search, Rocket } from "lucide-react";
import { DashboardLayout } from "@/components/layout/dashboard-layout";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { startupApi } from "@/lib/services";
import { formatDate, formatFundingStage } from "@/lib/utils";

export default function StartupsPage() {
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["startups", search],
    queryFn: () => startupApi.list({ search: search || undefined }).then((r) => r.data),
  });

  return (
    <DashboardLayout title="Startups" subtitle="Manage your startup submissions">
      <main className="flex-1 p-4 lg:p-8 space-y-6">
        <div className="flex flex-col sm:flex-row gap-4 justify-between">
          <div className="relative max-w-sm flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search startups..."
              className="pl-9"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <Link href="/startups/new">
            <Button className="gap-2">
              <Plus className="h-4 w-4" /> New Startup
            </Button>
          </Link>
        </div>

        {isLoading ? (
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {[1, 2, 3].map((i) => (
              <Skeleton key={i} className="h-40" />
            ))}
          </div>
        ) : data?.items?.length ? (
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {data.items.map((startup) => (
              <Link key={startup.id} href={`/startups/${startup.id}`}>
                <Card className="h-full hover:shadow-md transition-shadow cursor-pointer">
                  <CardHeader>
                    <div className="flex items-start justify-between">
                      <Rocket className="h-5 w-5 text-primary" />
                      <span className="text-xs px-2 py-1 rounded-full bg-muted capitalize">{startup.status}</span>
                    </div>
                    <CardTitle className="text-lg">{startup.name}</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm text-muted-foreground">{startup.industry}</p>
                    <div className="mt-3 flex justify-between text-xs text-muted-foreground">
                      <span>{formatFundingStage(startup.funding_stage)}</span>
                      <span>{formatDate(startup.created_at)}</span>
                    </div>
                    {startup.investor_readiness_score != null && (
                      <p className="mt-2 text-sm font-medium text-primary">
                        Score: {startup.investor_readiness_score}/100
                      </p>
                    )}
                  </CardContent>
                </Card>
              </Link>
            ))}
          </div>
        ) : (
          <Card className="p-12 text-center">
            <Rocket className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
            <h3 className="font-semibold text-lg">No startups yet</h3>
            <p className="text-muted-foreground mt-2 mb-4">Submit your first startup idea to get AI validation.</p>
            <Link href="/startups/new">
              <Button>Create Startup</Button>
            </Link>
          </Card>
        )}
      </main>
    </DashboardLayout>
  );
}
