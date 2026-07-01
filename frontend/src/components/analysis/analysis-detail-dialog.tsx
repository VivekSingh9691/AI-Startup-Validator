"use client";

import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import type { Analysis } from "@/types";

interface AnalysisDetailDialogProps {
  analysis: Analysis | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function AnalysisDetailDialog({ analysis, open, onOpenChange }: AnalysisDetailDialogProps) {
  if (!analysis) return null;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-2xl max-h-[85vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>{analysis.title}</DialogTitle>
          <DialogDescription>
            {analysis.score != null && `Score: ${analysis.score}/100 · `}
            {new Date(analysis.created_at).toLocaleString()}
          </DialogDescription>
        </DialogHeader>
        {analysis.summary && (
          <p className="text-sm text-muted-foreground leading-relaxed">{analysis.summary}</p>
        )}
        <pre className="mt-4 rounded-lg bg-muted p-4 text-xs overflow-x-auto whitespace-pre-wrap">
          {JSON.stringify(analysis.content, null, 2)}
        </pre>
      </DialogContent>
    </Dialog>
  );
}
