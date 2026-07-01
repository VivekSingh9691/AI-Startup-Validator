"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { DashboardLayout } from "@/components/layout/dashboard-layout";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { startupApi } from "@/lib/services";
import { FUNDING_STAGES } from "@/types";
import { getErrorMessage } from "@/lib/api";
import { useToast } from "@/hooks/use-toast";

const schema = z.object({
  name: z.string().min(2, "Name required"),
  industry: z.string().min(2, "Industry required"),
  target_audience: z.string().min(10, "Describe your target audience"),
  problem_statement: z.string().min(10, "Describe the problem"),
  solution: z.string().min(10, "Describe your solution"),
  revenue_model: z.string().min(5, "Describe revenue model"),
  funding_stage: z.string(),
  team_size: z.coerce.number().min(1).max(10000),
});

type FormData = z.infer<typeof schema>;

export default function NewStartupPage() {
  const router = useRouter();
  const { toast } = useToast();
  const [loading, setLoading] = useState(false);

  const { register, handleSubmit, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: { funding_stage: "pre_seed", team_size: 1 },
  });

  const onSubmit = async (data: FormData) => {
    setLoading(true);
    try {
      const { data: startup } = await startupApi.create(data);
      toast({ title: "Startup created", description: "Ready for AI analysis" });
      router.push(`/startups/${startup.id}`);
    } catch (err) {
      toast({ title: "Error", description: getErrorMessage(err), variant: "destructive" });
    } finally {
      setLoading(false);
    }
  };

  return (
    <DashboardLayout title="New Startup" subtitle="Submit your startup for AI validation">
      <main className="flex-1 p-4 lg:p-8 max-w-3xl">
        <Card>
          <CardHeader>
            <CardTitle>Startup Details</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              <div className="grid sm:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label>Startup Name</Label>
                  <Input {...register("name")} placeholder="Acme Inc." />
                  {errors.name && <p className="text-sm text-destructive">{errors.name.message}</p>}
                </div>
                <div className="space-y-2">
                  <Label>Industry</Label>
                  <Input {...register("industry")} placeholder="SaaS, FinTech, HealthTech..." />
                  {errors.industry && <p className="text-sm text-destructive">{errors.industry.message}</p>}
                </div>
              </div>

              {[
                { name: "target_audience" as const, label: "Target Audience", rows: 2 },
                { name: "problem_statement" as const, label: "Problem Statement", rows: 3 },
                { name: "solution" as const, label: "Solution", rows: 3 },
                { name: "revenue_model" as const, label: "Revenue Model", rows: 2 },
              ].map((field) => (
                <div key={field.name} className="space-y-2">
                  <Label>{field.label}</Label>
                  <textarea
                    {...register(field.name)}
                    rows={field.rows}
                    className="flex w-full rounded-md border border-input bg-background px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                  />
                  {errors[field.name] && (
                    <p className="text-sm text-destructive">{errors[field.name]?.message}</p>
                  )}
                </div>
              ))}

              <div className="grid sm:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label>Funding Stage</Label>
                  <select
                    {...register("funding_stage")}
                    className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                  >
                    {FUNDING_STAGES.map((s) => (
                      <option key={s.value} value={s.value}>{s.label}</option>
                    ))}
                  </select>
                </div>
                <div className="space-y-2">
                  <Label>Team Size</Label>
                  <Input type="number" min={1} {...register("team_size")} />
                  {errors.team_size && <p className="text-sm text-destructive">{errors.team_size.message}</p>}
                </div>
              </div>

              <Button type="submit" disabled={loading} className="w-full sm:w-auto">
                {loading ? "Submitting..." : "Submit Startup"}
              </Button>
            </form>
          </CardContent>
        </Card>
      </main>
    </DashboardLayout>
  );
}
