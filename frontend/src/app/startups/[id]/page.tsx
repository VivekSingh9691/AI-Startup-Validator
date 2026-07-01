"use client";

import { use, useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Brain, Play, FileDown, Loader2, Eye } from "lucide-react";
import { DashboardLayout } from "@/components/layout/dashboard-layout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { AnalysisDetailDialog } from "@/components/analysis/analysis-detail-dialog";
import { startupApi, analysisApi, reportApi } from "@/lib/services";
import { ANALYSIS_MODULES, type Analysis } from "@/types";
import { formatFundingStage } from "@/lib/utils";
import { getErrorMessage } from "@/lib/api";
import { useToast } from "@/hooks/use-toast";

export default function StartupDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const { toast } = useToast();
  const queryClient = useQueryClient();
  const [runningModule, setRunningModule] = useState<string | null>(null);
  const [selectedAnalysis, setSelectedAnalysis] = useState<Analysis | null>(null);

  const { data: startup, isLoading } = useQuery({
    queryKey: ["startup", id],
    queryFn: () => startupApi.get(id).then((r) => r.data),
  });

  const { data: analyses, isLoading: analysesLoading } = useQuery({
    queryKey: ["analyses", id],
    queryFn: () => analysisApi.list(id).then((r) => r.data),
  });

  const runAllMutation = useMutation({
    mutationFn: () => analysisApi.runAll(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["analyses", id] });
      queryClient.invalidateQueries({ queryKey: ["startup", id] });
      toast({ title: "Analysis complete", description: "All 12 modules have been processed" });
    },
    onError: (err) => toast({ title: "Error", description: getErrorMessage(err), variant: "destructive" }),
  });

  const runModule = async (analysisType: string) => {
    setRunningModule(analysisType);
    try {
      await analysisApi.run(id, analysisType);
      queryClient.invalidateQueries({ queryKey: ["analyses", id] });
      toast({ title: "Module complete", description: "Analysis saved successfully" });
    } catch (err) {
      toast({ title: "Error", description: getErrorMessage(err), variant: "destructive" });
    } finally {
      setRunningModule(null);
    }
  };

  const generateReport = async () => {
    try {
      const { data } = await reportApi.create(id, {
        title: `${startup?.name} Validation Report`,
        description: "Full AI validation report",
      });
      toast({ title: "Report created", description: "Download from Reports page" });
    } catch (err) {
      toast({ title: "Error", description: getErrorMessage(err), variant: "destructive" });
    }
  };

  const getAnalysisForType = (type: string) => analyses?.find((a) => a.analysis_type === type);

  if (isLoading) {
    return (
      <DashboardLayout title="Startup">
        <div className="p-8 space-y-4">
          <Skeleton className="h-8 w-64" />
          <Skeleton className="h-40 w-full" />
        </div>
      </DashboardLayout>
    );
  }

  if (!startup) return null;

  return (
    <DashboardLayout title={startup.name} subtitle={startup.industry}>
      <main className="flex-1 p-4 lg:p-8 space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Overview</CardTitle>
            <CardDescription>
              {formatFundingStage(startup.funding_stage)} · Team of {startup.team_size}
              {startup.investor_readiness_score != null && (
                <> · Investor Score: <strong>{startup.investor_readiness_score}/100</strong></>
              )}
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {[
              ["Problem", startup.problem_statement],
              ["Solution", startup.solution],
              ["Target Audience", startup.target_audience],
              ["Revenue Model", startup.revenue_model],
            ].map(([label, value]) => (
              <div key={label}>
                <h4 className="text-sm font-medium text-muted-foreground">{label}</h4>
                <p className="mt-1 text-sm">{value}</p>
              </div>
            ))}
          </CardContent>
        </Card>

        <div className="flex flex-wrap gap-3">
          <Button
            onClick={() => runAllMutation.mutate()}
            disabled={runAllMutation.isPending}
            className="gap-2"
          >
            {runAllMutation.isPending ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Brain className="h-4 w-4" />
            )}
            Run All Analyses
          </Button>
          <Button variant="outline" onClick={generateReport} className="gap-2">
            <FileDown className="h-4 w-4" /> Generate Report
          </Button>
        </div>

        <div>
          <h2 className="text-lg font-semibold mb-4">AI Analysis Modules</h2>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {ANALYSIS_MODULES.map((module) => {
              const analysis = getAnalysisForType(module.type);
              const isRunning = runningModule === module.type;

              return (
                <Card key={module.type} className={analysis ? "border-primary/30" : ""}>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-base">{module.label}</CardTitle>
                    {analysis?.score != null && (
                      <CardDescription>Score: {analysis.score}/100</CardDescription>
                    )}
                  </CardHeader>
                  <CardContent>
                    {analysesLoading ? (
                      <Skeleton className="h-16 w-full" />
                    ) : analysis ? (
                      <div className="space-y-2">
                        <p className="text-sm text-muted-foreground line-clamp-3">
                          {analysis.summary || "Analysis complete"}
                        </p>
                        <div className="flex flex-wrap gap-2">
                          <Button
                            size="sm"
                            variant="secondary"
                            onClick={() => setSelectedAnalysis(analysis)}
                            className="gap-1"
                          >
                            <Eye className="h-3 w-3" /> View
                          </Button>
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => runModule(module.type)}
                            disabled={isRunning}
                            className="gap-1"
                          >
                            {isRunning ? <Loader2 className="h-3 w-3 animate-spin" /> : <Play className="h-3 w-3" />}
                            Re-run
                          </Button>
                        </div>
                      </div>
                    ) : (
                      <Button
                        size="sm"
                        onClick={() => runModule(module.type)}
                        disabled={isRunning}
                        className="gap-1"
                      >
                        {isRunning ? <Loader2 className="h-3 w-3 animate-spin" /> : <Play className="h-3 w-3" />}
                        Run Analysis
                      </Button>
                    )}
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </div>
        <AnalysisDetailDialog
          analysis={selectedAnalysis}
          open={!!selectedAnalysis}
          onOpenChange={(open) => !open && setSelectedAnalysis(null)}
        />
      </main>
    </DashboardLayout>
  );
}
