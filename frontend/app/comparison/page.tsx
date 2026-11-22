"use client";

import React, { useState, useEffect } from "react";
import {
  Scale,
  Play,
  RotateCcw,
  CheckCircle2,
  AlertTriangle,
  Clock,
  Cpu,
  Atom,
  Info,
  Layers,
  Sparkles,
} from "lucide-react";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { PageHeader } from "@/components/ui/page-header";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";

interface ModelBenchmarkResult {
  model_name: string;
  model_family: string;
  input_dimension: number;
  test_accuracy: number;
  test_macro_f1: number;
  training_time_seconds: number;
  inference_latency_ms_per_sample: number;
  parameter_count: number;
  circuit_qubit_count?: number | null;
  circuit_depth?: number | null;
  simulator_backend: string;
  execution_device: string;
}

interface BenchmarkComparisonReport {
  benchmark_id: string;
  timestamp: string;
  dataset_name: string;
  dataset_version: string;
  dataset_manifest_sha256: string;
  train_sample_count: number;
  test_sample_count: number;
  target_dimension: number;
  results: ModelBenchmarkResult[];
  fastest_inference_model: string;
  highest_accuracy_model: string;
  classical_accuracy_baseline: number;
  quantum_accuracy_result: number;
  quantum_simulation_overhead_ratio: number;
  scientific_conclusions: string;
  quantum_limitations: string;
}

export default function ClassicalQuantumComparisonPage() {
  const [targetDim, setTargetDim] = useState<4 | 8>(4);
  const [includeTrainableVqc, setIncludeTrainableVqc] = useState<boolean>(true);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [report, setReport] = useState<BenchmarkComparisonReport | null>(null);

  const fetchBenchmark = async () => {
    setLoading(true);
    setError(null);
    try {
      const url = `/api/experiments/benchmark?dataset_name=qv_synthetic_benchmark&dataset_version=1.0.0&target_dim=${targetDim}&include_trainable_vqc=${includeTrainableVqc}`;
      const res = await fetch(url);
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `Benchmark run failed with status ${res.status}`);
      }
      const data: BenchmarkComparisonReport = await res.json();
      setReport(data);
    } catch (err: any) {
      setError(err?.message || "Failed to execute comparative benchmark suite.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBenchmark();
  }, [targetDim]);

  return (
    <div className="space-y-5">
      <PageHeader
        title="Model Comparison Matrix"
        subtitle="Head-to-head evaluation across identical latent partitions • Classical baselines vs PennyLane & Qiskit Aer"
        breadcrumbs={[{ label: "Overview", href: "/" }, { label: "Model Comparison" }]}
        badges={<Badge variant="mono">CPU Simulator Benchmarks</Badge>}
      />

      {/* Control Strip */}
      <Card>
        <CardContent className="p-4 flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-4 text-xs">
            <div>
              <span className="text-mutedText mr-2 font-medium">Quantum Target Register:</span>
              <div className="inline-flex rounded-md border border-borderSubtle bg-subtle p-0.5">
                <button
                  type="button"
                  onClick={() => setTargetDim(4)}
                  className={`px-3 py-1 rounded text-xs font-mono font-medium transition-colors ${
                    targetDim === 4 ? "bg-surface text-primaryText shadow-sm" : "text-mutedText hover:text-primaryText"
                  }`}
                >
                  d=4 Qubits
                </button>
                <button
                  type="button"
                  onClick={() => setTargetDim(8)}
                  className={`px-3 py-1 rounded text-xs font-mono font-medium transition-colors ${
                    targetDim === 8 ? "bg-surface text-primaryText shadow-sm" : "text-mutedText hover:text-primaryText"
                  }`}
                >
                  d=8 Qubits
                </button>
              </div>
            </div>

            <label className="flex items-center gap-2 cursor-pointer text-secondaryText">
              <input
                type="checkbox"
                checked={includeTrainableVqc}
                onChange={(e) => setIncludeTrainableVqc(e.target.checked)}
                className="rounded border-borderSubtle text-accent focus:ring-0"
              />
              <span>Include Parameter-Shift Trainable VQC</span>
            </label>
          </div>

          <Button
            onClick={fetchBenchmark}
            disabled={loading}
            className="w-full sm:w-auto text-xs gap-1.5"
          >
            <Play className="w-3.5 h-3.5" />
            {loading ? "Running 5-Model Sweep..." : "Re-run Empirical Suite"}
          </Button>
        </CardContent>
      </Card>

      {error && (
        <div className="p-3 rounded-md bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {loading && !report && (
        <div className="h-64 rounded-lg border border-borderSubtle bg-surface flex flex-col items-center justify-center p-8 text-center space-y-3">
          <div className="w-8 h-8 rounded-full border-2 border-accent border-t-transparent animate-spin" />
          <p className="text-xs font-medium text-primaryText">Executing Head-to-Head Benchmark Across 5 Paradigms</p>
          <p className="text-[11px] text-mutedText font-mono">LogisticRegression &bull; RBF-SVC &bull; MLP &bull; PennyLane VQC &bull; Qiskit Aer</p>
        </div>
      )}

      {report && (
        <div className="space-y-4">
          {/* Executive Comparative Findings Card */}
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-3 font-mono text-center">
            <div className="p-3 rounded-lg bg-surface border border-borderSubtle">
              <div className="text-[10px] text-mutedText uppercase tracking-wider">Top Classical Accuracy</div>
              <div className="text-lg font-bold text-primaryText mt-1">
                {(report.classical_accuracy_baseline * 100).toFixed(1)}%
              </div>
              <div className="text-[10px] text-mutedText mt-0.5 truncate">{report.highest_accuracy_model}</div>
            </div>

            <div className="p-3 rounded-lg bg-surface border border-borderSubtle">
              <div className="text-[10px] text-mutedText uppercase tracking-wider">Top Quantum Accuracy</div>
              <div className="text-lg font-bold text-accent mt-1">
                {(report.quantum_accuracy_result * 100).toFixed(1)}%
              </div>
              <div className="text-[10px] text-mutedText mt-0.5">Hilbert Angle Embedding</div>
            </div>

            <div className="p-3 rounded-lg bg-surface border border-borderSubtle">
              <div className="text-[10px] text-mutedText uppercase tracking-wider">Simulation Overhead</div>
              <div className="text-lg font-bold text-rose-400 mt-1">
                {report.quantum_simulation_overhead_ratio.toFixed(1)}x
              </div>
              <div className="text-[10px] text-mutedText mt-0.5">CPU Statevector Latency</div>
            </div>

            <div className="p-3 rounded-lg bg-surface border border-borderSubtle">
              <div className="text-[10px] text-mutedText uppercase tracking-wider">Identical Partitions</div>
              <div className="text-lg font-bold text-primaryText mt-1">
                {report.train_sample_count} / {report.test_sample_count}
              </div>
              <div className="text-[10px] text-mutedText mt-0.5">Train / Test Samples</div>
            </div>
          </div>

          {/* Model Comparison Table */}
          <Card>
            <CardHeader className="pb-2 border-b border-borderSubtle">
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle className="text-sm font-semibold">Head-to-Head Paradigm Evaluation Matrix</CardTitle>
                  <CardDescription className="text-xs">
                    All models trained and tested on strictly identical PCA latent representations (target dimension $d={report.target_dimension}$).
                  </CardDescription>
                </div>
                <Badge variant="mono">N={report.test_sample_count} Test Specimens</Badge>
              </div>
            </CardHeader>
            <CardContent className="pt-2">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead className="text-[11px]">Paradigm & Model</TableHead>
                    <TableHead className="text-[11px] text-center">Family</TableHead>
                    <TableHead className="text-[11px] text-center">Test Acc</TableHead>
                    <TableHead className="text-[11px] text-center">Macro F1</TableHead>
                    <TableHead className="text-[11px] text-center">Train Time</TableHead>
                    <TableHead className="text-[11px] text-center">Latency / Sample</TableHead>
                    <TableHead className="text-[11px] text-center">Parameters</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {report.results.map((m, idx) => {
                    const isQuantum = m.model_family.startsWith("quantum");
                    return (
                      <TableRow key={idx}>
                        <TableCell className="font-semibold text-xs text-primaryText">
                          <div className="flex items-center gap-1.5">
                            {isQuantum ? (
                              <Atom className="w-3.5 h-3.5 text-accent shrink-0" />
                            ) : (
                              <Cpu className="w-3.5 h-3.5 text-secondaryText shrink-0" />
                            )}
                            <span>{m.model_name}</span>
                          </div>
                          <div className="text-[10px] text-mutedText font-mono mt-0.5 pl-5">
                            {m.simulator_backend}
                          </div>
                        </TableCell>
                        <TableCell className="text-center font-mono text-[11px]">
                          <Badge variant={isQuantum ? "gold" : "neutral"}>
                            {m.model_family}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-center font-mono text-xs font-bold text-primaryText">
                          {(m.test_accuracy * 100).toFixed(1)}%
                        </TableCell>
                        <TableCell className="text-center font-mono text-xs">
                          {m.test_macro_f1.toFixed(4)}
                        </TableCell>
                        <TableCell className="text-center font-mono text-xs text-mutedText">
                          {m.training_time_seconds.toFixed(4)}s
                        </TableCell>
                        <TableCell className="text-center font-mono text-xs font-semibold">
                          <span className={isQuantum ? "text-rose-400" : "text-emerald-400"}>
                            {m.inference_latency_ms_per_sample.toFixed(2)} ms
                          </span>
                        </TableCell>
                        <TableCell className="text-center font-mono text-xs text-mutedText">
                          {m.parameter_count}
                        </TableCell>
                      </TableRow>
                    );
                  })}
                </TableBody>
              </Table>
            </CardContent>
          </Card>

          {/* Latency Comparison Bars */}
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-xs font-semibold uppercase tracking-wider text-secondaryText">
                Empirical Inference Latency Comparison (ms / sample on CPU)
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {report.results.map((m, idx) => {
                const maxLat = Math.max(...report.results.map((r) => r.inference_latency_ms_per_sample), 0.1);
                const widthPct = Math.max(3, (m.inference_latency_ms_per_sample / maxLat) * 100);
                const isQuantum = m.model_family.startsWith("quantum");
                return (
                  <div key={idx} className="space-y-1">
                    <div className="flex justify-between text-xs font-mono">
                      <span className="text-secondaryText truncate max-w-sm">{m.model_name}</span>
                      <span className={isQuantum ? "text-rose-400 font-bold" : "text-emerald-400 font-bold"}>
                        {m.inference_latency_ms_per_sample.toFixed(3)} ms
                      </span>
                    </div>
                    <div className="h-2 rounded bg-subtle overflow-hidden">
                      <div
                        style={{ width: `${widthPct}%` }}
                        className={`h-full rounded transition-all ${
                          isQuantum ? "bg-rose-500" : "bg-emerald-500"
                        }`}
                      />
                    </div>
                  </div>
                );
              })}
            </CardContent>
          </Card>

          {/* Transparent Scientific Limitations & Conclusions */}
          <Card variant="subtle" className="border-borderSubtle">
            <CardHeader className="pb-2">
              <CardTitle className="text-xs font-semibold uppercase tracking-wider text-secondaryText flex items-center gap-1.5">
                <Info className="w-4 h-4 text-accent" />
                Scientific Assessment & Academic Disclaimer
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-xs text-secondaryText leading-relaxed">
              <p>
                <strong>Scientific Conclusions: </strong>
                {report.scientific_conclusions}
              </p>
              <div className="p-3 rounded bg-surface border border-borderSubtle font-mono text-[11px] text-mutedText">
                <span className="text-amber-400 font-semibold block mb-0.5">ACADEMIC NOTICE ON QUANTUM SIMULATION:</span>
                {report.quantum_limitations}
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
