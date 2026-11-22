"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { FileText, Printer, Download, ArrowLeft } from "lucide-react";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { PageHeader } from "@/components/ui/page-header";
import { EmptyState, LoadingState } from "@/components/ui/empty-state";
import { AnalysisRecord, useHistory } from "@/context/HistoryContext";

export default function ForensicReportPage() {
  const params = useParams();
  const id = String(params?.id || "");
  const { records } = useHistory();

  const [record, setRecord] = useState<AnalysisRecord | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    const localMatch = records.find((r) => r.id === id);
    if (localMatch) {
      setRecord(localMatch);
      setLoading(false);
      return;
    }

    if (!id || id === "sample") {
      setRecord(records[0] || null);
      setLoading(false);
      return;
    }

    fetch(`/api/history/${encodeURIComponent(id)}`, { cache: "no-store" })
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (active && data?.record) setRecord(data.record);
      })
      .catch(() => {})
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [id, records]);

  const handleDownloadJson = () => {
    if (!record) return;
    const blob = new Blob([JSON.stringify(record.fullResult || record, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `qveritas-report-${record.id}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-5">
      <PageHeader
        title="Forensic Research Report"
        subtitle={`Report Reference: ${record?.id || id || "None Selected"}`}
        breadcrumbs={[
          { label: "Overview", href: "/" },
          { label: "Analysis History", href: "/history" },
          { label: "Research Report" },
        ]}
        badges={<Badge variant="mono">QV-EVIDENCE-V1</Badge>}
        actions={
          <>
            <Button variant="outline" size="sm" onClick={() => window.print()} disabled={!record}>
              <Printer className="w-3.5 h-3.5 mr-1" />
              Print
            </Button>
            <Button variant="outline" size="sm" onClick={handleDownloadJson} disabled={!record}>
              <Download className="w-3.5 h-3.5 mr-1" />
              Export JSON
            </Button>
            <Link href="/history">
              <Button variant="secondary" size="sm" className="gap-1">
                <ArrowLeft className="w-3.5 h-3.5" />
                Ledger
              </Button>
            </Link>
          </>
        }
      />

      {loading ? (
        <LoadingState label="Loading forensic report dossier..." />
      ) : record ? (
        <Card variant="liquid">
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span className="flex items-center gap-2">
                <FileText className="w-4 h-4 text-[#526a4e] dark:text-[#8fa28a]" />
                {record.fileName}
              </span>
              <Badge variant="gold">{record.classificationLabel}</Badge>
            </CardTitle>
            <CardDescription>
              Executed {new Date(record.timestamp).toLocaleString()} • {record.mediaType.toUpperCase()} • Qubit Register d={record.targetDim}
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-4 gap-3 font-mono text-xs">
              <div className="p-3 rounded-sm surface-solid">
                <span className="text-mutedText text-[10px]">Mahalanobis Distance</span>
                <p className="font-semibold text-primaryText mt-0.5">
                  {record.mahalanobisDistance?.toFixed(4) ?? "N/A"}
                </p>
              </div>
              <div className="p-3 rounded-sm surface-solid">
                <span className="text-mutedText text-[10px]">Anomaly Score</span>
                <p className="font-semibold text-primaryText mt-0.5">
                  {record.anomalyScore?.toFixed(4) ?? "N/A"}
                </p>
              </div>
              <div className="p-3 rounded-sm surface-solid">
                <span className="text-mutedText text-[10px]">Quantum Runtime</span>
                <p className="font-semibold text-primaryText mt-0.5">
                  {record.quantumExecutionMs?.toFixed(2) ?? "0.00"} ms
                </p>
              </div>
              <div className="p-3 rounded-sm surface-solid">
                <span className="text-mutedText text-[10px]">Total Pipeline</span>
                <p className="font-semibold text-primaryText mt-0.5">
                  {record.totalMs?.toFixed(2) ?? "0.00"} ms
                </p>
              </div>
            </div>

            {record.fullResult && (
              <div className="surface-inset rounded-md p-3">
                <div className="text-[10px] font-mono uppercase text-mutedText mb-1.5">
                  Raw Verified Scientific Payload
                </div>
                <pre className="text-[10px] font-mono text-secondaryText overflow-x-auto max-h-80">
                  {JSON.stringify(record.fullResult, null, 2)}
                </pre>
              </div>
            )}
          </CardContent>
        </Card>
      ) : (
        <EmptyState
          icon={<FileText className="w-5 h-5" />}
          title="No Report Data Available"
          description="Run an image or video analysis first, then select 'Inspect' or 'Report' from the Analysis History ledger to view its verified scientific dossier."
          action={
            <Link href="/analyze">
              <Button size="sm">Run New Analysis</Button>
            </Link>
          }
        />
      )}
    </div>
  );
}
