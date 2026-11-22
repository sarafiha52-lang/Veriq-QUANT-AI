"use client";

import React, { useState } from "react";
import {
  FlaskConical,
  Play,
  RotateCcw,
  CheckCircle2,
  AlertTriangle,
  Download,
  Activity,
  Layers,
  Scale,
  Sliders,
  TrendingDown,
  Info,
} from "lucide-react";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { PageHeader } from "@/components/ui/page-header";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";

interface EvaluationMetrics {
  accuracy: number;
  macro_precision: number;
  macro_recall: number;
  macro_f1: number;
  weighted_f1: number;
  roc_auc?: number | null;
  brier_score: number;
  classes: string[];
  confusion_matrix: number[][];
  support_per_class: Record<string, number>;
  total_test_samples: number;
  eval_timestamp: string;
  dataset_manifest_sha256: string;
  calibration_report?: {
    calibration_status: string;
    validation_sample_count: number;
    optimal_confidence_threshold: number;
    optimal_max_entropy_threshold: number;
    validation_coverage: number;
    validation_selective_risk: number;
    baseline_unfiltered_error_rate: number;
    multi_class_brier_score: number;
    expected_calibration_error: number;
    evidence_warning?: string | null;
  } | null;
}

interface ResearchReport {
  experiment_id: string;
  report_id?: string;
  title: string;
  timestamp: string;
  dataset_name: string;
  dataset_version: string;
  manifest_sha256: string;
  model_name: string;
  model_version: string;
  feature_backbone: string;
  train_samples: number;
  test_samples: number;
  metrics: EvaluationMetrics;
  error_cases?: any[];
  executive_summary: string;
}

interface CrossDatasetReport {
  source_model: string;
  source_version: string;
  source_manifest_sha256: string;
  source_test_accuracy?: number | null;
  target_dataset_name: string;
  target_manifest_sha256: string;
  target_samples: number;
  target_metrics: EvaluationMetrics;
  domain_shift_accuracy_drop?: number | null;
  domain_shift_f1_drop?: number | null;
  scientific_interpretation: string;
}

export default function ExperimentsPage() {
  const [datasetName, setDatasetName] = useState<string>("qv_synthetic_benchmark");
  const [datasetVersion, setDatasetVersion] = useState<string>("1.0.0");
  const [experimentTitle, setExperimentTitle] = useState<string>("Supervised Multi-Class Media Forensics Evaluation");
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [report, setReport] = useState<ResearchReport | null>(null);

  // Cross-dataset state
  const [crossLoading, setCrossLoading] = useState<boolean>(false);
  const [crossTarget, setCrossTarget] = useState<string>("qv_synthetic_benchmark");
  const [crossReport, setCrossReport] = useState<CrossDatasetReport | null>(null);
  const [crossError, setCrossError] = useState<string | null>(null);

  const handleRunExperiment = async () => {
    setLoading(true);
    setError(null);
    setReport(null);

    try {
      const queryUrl = `/api/experiments/evaluate?dataset_name=${encodeURIComponent(
        datasetName
      )}&dataset_version=${encodeURIComponent(datasetVersion)}&title=${encodeURIComponent(experimentTitle)}`;

      const res = await fetch(queryUrl, { method: "POST" });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `Experiment failed with status ${res.status}`);
      }

      const data: ResearchReport = await res.json();
      setReport(data);
    } catch (err: any) {
      setError(err?.message || "Failed to execute supervised experiment.");
    } finally {
      setLoading(false);
    }
  };

  const handleRunCrossDataset = async () => {
    setCrossLoading(true);
    setCrossError(null);
    setCrossReport(null);

    try {
      const queryUrl = `/api/experiments/cross-dataset?source_dataset_name=${encodeURIComponent(
        datasetName
      )}&source_dataset_version=${encodeURIComponent(
        datasetVersion
      )}&target_dataset_name=${encodeURIComponent(crossTarget)}&target_dataset_version=1.0.0`;

      const res = await fetch(queryUrl, { method: "POST" });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `Cross-dataset evaluation failed with status ${res.status}`);
      }

      const data: CrossDatasetReport = await res.json();
      setCrossReport(data);
    } catch (err: any) {
      setCrossError(err?.message || "Failed to execute cross-dataset domain shift evaluation.");
    } finally {
      setCrossLoading(false);
    }
  };

  const handleDownloadReportJSON = () => {
    if (!report) return;
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `qveritas-experiment-report-${report.experiment_id || report.report_id}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-5">
      <PageHeader
        title="Experiments & Calibration Laboratory"
        subtitle="Supervised classifier evaluation • Validation-based uncertainty calibration • Cross-dataset domain shift"
        breadcrumbs={[{ label: "Overview", href: "/" }, { label: "Experiments" }]}
        badges={<Badge variant="mono">Reproducible JSON/MD Reports</Badge>}
      />

      {/* Control Card */}
      <Card>
        <CardHeader className="pb-3 border-b border-borderSubtle">
          <CardTitle className="text-sm font-semibold">Experiment Setup & Execution</CardTitle>
          <CardDescription className="text-xs">
            Trains the supervised vision head on the training split, calibrates selective prediction thresholds on validation, and reports test metrics.
          </CardDescription>
        </CardHeader>
        <CardContent className="pt-4 space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-medium text-secondaryText mb-1">
                Evaluation Dataset
              </label>
              <input
                type="text"
                value={datasetName}
                onChange={(e) => setDatasetName(e.target.value)}
                className="w-full text-xs rounded-md bg-subtle border border-borderSubtle p-2 text-primaryText font-mono outline-none focus:border-accent"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-secondaryText mb-1">
                Dataset Version
              </label>
              <input
                type="text"
                value={datasetVersion}
                onChange={(e) => setDatasetVersion(e.target.value)}
                className="w-full text-xs rounded-md bg-subtle border border-borderSubtle p-2 text-primaryText font-mono outline-none focus:border-accent"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-secondaryText mb-1">
                Experiment Title
              </label>
              <input
                type="text"
                value={experimentTitle}
                onChange={(e) => setExperimentTitle(e.target.value)}
                className="w-full text-xs rounded-md bg-subtle border border-borderSubtle p-2 text-primaryText outline-none focus:border-accent"
              />
            </div>
          </div>

          {error && (
            <div className="p-3 rounded-md bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div className="flex justify-end gap-2">
            <Button
              onClick={handleRunExperiment}
              disabled={loading}
              className="gap-2 text-xs"
            >
              <Play className="w-3.5 h-3.5" />
              {loading ? "Training & Evaluating..." : "Run Supervised Experiment"}
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Results Workspace */}
      {report && (
        <div className="space-y-4">
          {/* Executive Summary Card */}
          <Card>
            <CardHeader className="pb-3 border-b border-borderSubtle">
              <div className="flex items-start justify-between">
                <div>
                  <CardTitle className="text-base font-bold text-primaryText flex items-center gap-2">
                    <CheckCircle2 className="w-5 h-5 text-emerald-400" />
                    {report.title}
                  </CardTitle>
                  <CardDescription className="text-xs font-mono mt-0.5">
                    Report ID: {report.experiment_id || report.report_id} &bull; Model: {report.model_name} (v{report.model_version}) &bull; Backbone: {report.feature_backbone}
                  </CardDescription>
                </div>
                <Button variant="outline" size="sm" onClick={handleDownloadReportJSON} className="gap-1.5 text-xs">
                  <Download className="w-3.5 h-3.5" />
                  JSON
                </Button>
              </div>
            </CardHeader>
            <CardContent className="pt-4 space-y-4">
              <p className="text-xs text-secondaryText leading-relaxed">
                {report.executive_summary}
              </p>

              {/* Core Empirical Metrics Grid */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 font-mono text-center">
                <div className="p-3 rounded bg-subtle border border-borderSubtle">
                  <div className="text-[10px] text-mutedText uppercase tracking-wider">Test Accuracy</div>
                  <div className="text-lg font-bold text-primaryText mt-1">
                    {(report.metrics.accuracy * 100).toFixed(1)}%
                  </div>
                  <div className="text-[10px] text-mutedText mt-0.5">{report.test_samples} Held-out Samples</div>
                </div>

                <div className="p-3 rounded bg-subtle border border-borderSubtle">
                  <div className="text-[10px] text-mutedText uppercase tracking-wider">Macro F1 Score</div>
                  <div className="text-lg font-bold text-primaryText mt-1">
                    {report.metrics.macro_f1.toFixed(4)}
                  </div>
                  <div className="text-[10px] text-mutedText mt-0.5">Weighted: {report.metrics.weighted_f1.toFixed(4)}</div>
                </div>

                <div className="p-3 rounded bg-subtle border border-borderSubtle">
                  <div className="text-[10px] text-mutedText uppercase tracking-wider">Brier Calibration</div>
                  <div className="text-lg font-bold text-primaryText mt-1">
                    {report.metrics.brier_score.toFixed(4)}
                  </div>
                  <div className="text-[10px] text-mutedText mt-0.5">Target: &lt; 0.1500</div>
                </div>

                <div className="p-3 rounded bg-subtle border border-borderSubtle">
                  <div className="text-[10px] text-mutedText uppercase tracking-wider">ROC-AUC (Macro)</div>
                  <div className="text-lg font-bold text-primaryText mt-1">
                    {report.metrics.roc_auc !== null && report.metrics.roc_auc !== undefined
                      ? report.metrics.roc_auc.toFixed(4)
                      : "N/A"}
                  </div>
                  <div className="text-[10px] text-mutedText mt-0.5">One-vs-Rest Multiclass</div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Confusion Matrix and Calibration Cards Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {/* 3x3 Confusion Matrix */}
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-xs font-semibold uppercase tracking-wider text-secondaryText">
                  Empirical Confusion Matrix (Held-out Test Split)
                </CardTitle>
                <CardDescription className="text-xs">
                  Rows denote ground truth specimens; columns denote model predictions.
                </CardDescription>
              </CardHeader>
              <CardContent className="pt-2">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead className="text-[11px]">True \ Pred</TableHead>
                      {report.metrics.classes.map((cls) => (
                        <TableHead key={cls} className="text-[11px] text-center font-mono">
                          {cls.slice(0, 5)}
                        </TableHead>
                      ))}
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {report.metrics.confusion_matrix.map((row, rowIdx) => (
                      <TableRow key={rowIdx}>
                        <TableCell className="font-mono text-xs font-semibold text-primaryText">
                          {report.metrics.classes[rowIdx]}
                        </TableCell>
                        {row.map((val, colIdx) => (
                          <TableCell
                            key={colIdx}
                            className={`font-mono text-xs text-center font-bold ${
                              rowIdx === colIdx ? "text-emerald-400 bg-emerald-500/5" : "text-rose-400 bg-rose-500/5"
                            }`}
                          >
                            {val}
                          </TableCell>
                        ))}
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </CardContent>
            </Card>

            {/* Uncertainty Calibration Card */}
            <Card>
              <CardHeader className="pb-2">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-xs font-semibold uppercase tracking-wider text-secondaryText flex items-center gap-1.5">
                    <Sliders className="w-4 h-4 text-accent" />
                    Selective Prediction Calibration
                  </CardTitle>
                  <Badge variant={report.metrics.calibration_report?.calibration_status === "CALIBRATED_EMPIRICAL" ? "success" : "warning"}>
                    {report.metrics.calibration_report?.calibration_status || "UNVERIFIED"}
                  </Badge>
                </div>
                <CardDescription className="text-xs">
                  Rejection thresholds tuned exclusively on validation split ($N={report.metrics.calibration_report?.validation_sample_count || 0}$).
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-3 pt-2">
                {report.metrics.calibration_report ? (
                  <>
                    <div className="grid grid-cols-2 gap-2 text-xs font-mono">
                      <div className="p-2 rounded bg-subtle border border-borderSubtle">
                        <div className="text-[10px] text-mutedText uppercase">Optimal Tau (Conf)</div>
                        <div className="font-bold text-accent mt-0.5">
                          {(report.metrics.calibration_report.optimal_confidence_threshold * 100).toFixed(1)}%
                        </div>
                      </div>
                      <div className="p-2 rounded bg-subtle border border-borderSubtle">
                        <div className="text-[10px] text-mutedText uppercase">Max Entropy Limit</div>
                        <div className="font-bold text-accent mt-0.5">
                          {report.metrics.calibration_report.optimal_max_entropy_threshold.toFixed(2)}
                        </div>
                      </div>
                      <div className="p-2 rounded bg-subtle border border-borderSubtle">
                        <div className="text-[10px] text-mutedText uppercase">Val Coverage</div>
                        <div className="font-bold text-primaryText mt-0.5">
                          {(report.metrics.calibration_report.validation_coverage * 100).toFixed(1)}%
                        </div>
                      </div>
                      <div className="p-2 rounded bg-subtle border border-borderSubtle">
                        <div className="text-[10px] text-mutedText uppercase">Selective Risk</div>
                        <div className="font-bold text-primaryText mt-0.5">
                          {(report.metrics.calibration_report.validation_selective_risk * 100).toFixed(1)}%
                        </div>
                      </div>
                    </div>

                    {report.metrics.calibration_report.evidence_warning && (
                      <div className="p-2 rounded bg-amber-500/10 border border-amber-500/30 text-amber-300 text-[11px] flex items-start gap-1.5">
                        <AlertTriangle className="w-3.5 h-3.5 mt-0.5 shrink-0" />
                        <span>{report.metrics.calibration_report.evidence_warning}</span>
                      </div>
                    )}
                  </>
                ) : (
                  <p className="text-xs text-mutedText">No calibration telemetry reported.</p>
                )}
              </CardContent>
            </Card>
          </div>

          {/* Cross-Dataset Domain Shift Evaluation Sub-Lab */}
          <Card className="border-accent/30">
            <CardHeader className="pb-3 border-b border-borderSubtle">
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle className="text-sm font-semibold flex items-center gap-2">
                    <TrendingDown className="w-4 h-4 text-accent" />
                    Cross-Dataset Domain Shift & Robustness Evaluation
                  </CardTitle>
                  <CardDescription className="text-xs mt-0.5">
                    Evaluates the active model on an independent benchmark to quantify performance degradation under out-of-distribution artifacts.
                  </CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent className="pt-4 space-y-4">
              <div className="flex flex-col sm:flex-row items-center gap-3">
                <div className="flex-1 w-full">
                  <label className="block text-xs font-medium text-secondaryText mb-1">
                    Target Evaluation Benchmark
                  </label>
                  <input
                    type="text"
                    value={crossTarget}
                    onChange={(e) => setCrossTarget(e.target.value)}
                    placeholder="e.g. faceforensics_pp, celeb_df_v2, genimage"
                    className="w-full text-xs rounded-md bg-subtle border border-borderSubtle p-2 text-primaryText font-mono outline-none focus:border-accent"
                  />
                </div>
                <div className="sm:self-end w-full sm:w-auto">
                  <Button
                    onClick={handleRunCrossDataset}
                    disabled={crossLoading}
                    variant="outline"
                    className="w-full sm:w-auto text-xs gap-1.5"
                  >
                    <Activity className="w-3.5 h-3.5" />
                    {crossLoading ? "Evaluating Shift..." : "Evaluate Domain Shift"}
                  </Button>
                </div>
              </div>

              {crossError && (
                <div className="p-3 rounded-md bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs">
                  {crossError}
                </div>
              )}

              {crossReport && (
                <div className="p-3.5 rounded bg-subtle border border-borderSubtle space-y-3">
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 font-mono text-xs">
                    <div className="p-2 rounded bg-surface border border-borderSubtle">
                      <div className="text-[10px] text-mutedText">Source Accuracy</div>
                      <div className="font-bold text-primaryText mt-0.5">
                        {crossReport.source_test_accuracy ? `${(crossReport.source_test_accuracy * 100).toFixed(1)}%` : "N/A"}
                      </div>
                    </div>
                    <div className="p-2 rounded bg-surface border border-borderSubtle">
                      <div className="text-[10px] text-mutedText">Target Accuracy</div>
                      <div className="font-bold text-primaryText mt-0.5">
                        {(crossReport.target_metrics.accuracy * 100).toFixed(1)}%
                      </div>
                    </div>
                    <div className="p-2 rounded bg-surface border border-borderSubtle">
                      <div className="text-[10px] text-mutedText">Accuracy Drop</div>
                      <div className="font-bold text-rose-400 mt-0.5">
                        {crossReport.domain_shift_accuracy_drop !== null && crossReport.domain_shift_accuracy_drop !== undefined
                          ? `${(crossReport.domain_shift_accuracy_drop * 100).toFixed(1)}%`
                          : "0.0%"}
                      </div>
                    </div>
                    <div className="p-2 rounded bg-surface border border-borderSubtle">
                      <div className="text-[10px] text-mutedText">Target Samples</div>
                      <div className="font-bold text-primaryText mt-0.5">{crossReport.target_samples}</div>
                    </div>
                  </div>

                  <p className="text-xs text-secondaryText italic font-serif">
                    &ldquo;{crossReport.scientific_interpretation}&rdquo;
                  </p>
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
