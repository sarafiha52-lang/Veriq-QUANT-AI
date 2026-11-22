"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  Atom,
  Cpu,
  Play,
  ServerOff,
  Activity,
  Clock,
  ArrowRight,
  Info,
} from "lucide-react";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { PageHeader } from "@/components/ui/page-header";
import { EmptyState } from "@/components/ui/empty-state";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";
import { useHistory } from "@/context/HistoryContext";
import { useToast } from "@/components/ui/toast";

export default function QuantumWorkstationPage() {
  const { records } = useHistory();
  const { pushToast } = useToast();

  const [qubits, setQubits] = useState<4 | 8>(4);
  const [layers, setLayers] = useState<number>(2);
  const [backendChoice, setBackendChoice] = useState<"pennylane" | "qiskit">("pennylane");
  const [health, setHealth] = useState<any>(null);
  const [runningBenchmark, setRunningBenchmark] = useState(false);
  const [benchmarkResult, setBenchmarkResult] = useState<any>(null);

  useEffect(() => {
    fetch("/api/health", { cache: "no-store" })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => d && setHealth(d))
      .catch(() => {});
  }, []);

  const runSimulatorBenchmark = async () => {
    setRunningBenchmark(true);
    try {
      const res = await fetch(`/api/experiments/benchmark?target_dim=${qubits}`, {
        method: "POST",
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        pushToast(data.detail || "Failed to execute simulator benchmark.", "error");
        return;
      }
      setBenchmarkResult(data);
      pushToast(`Executed ${qubits}-qubit simulator benchmark.`, "success");
    } catch {
      pushToast("Backend unreachable for simulator benchmark.", "error");
    } finally {
      setRunningBenchmark(false);
    }
  };

  return (
    <div className="space-y-5">
      <PageHeader
        title="Quantum Workstation"
        subtitle="CPU Statevector Circuit Topology, Encoding Inspection, and Simulator Provenance"
        breadcrumbs={[{ label: "Overview", href: "/" }, { label: "Quantum Workstation" }]}
        badges={
          <>
            <Badge variant="sage">SIMULATOR: CPU ONLY</Badge>
            <Badge variant="warning">QPU HARDWARE: UNAVAILABLE</Badge>
          </>
        }
        actions={
          <Link href="/analyze">
            <Button size="sm" className="gap-1.5">
              <span>Run Hybrid Inference</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Button>
          </Link>
        }
      />

      {/* 1. Strict Execution Mode Separation */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card variant="liquid">
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span>PennyLane Simulator</span>
              <Badge variant="sage" className="text-[9px]">ACTIVE</Badge>
            </CardTitle>
            <CardDescription>Primary inference VQC engine</CardDescription>
          </CardHeader>
          <CardContent className="text-[11px] space-y-1.5 font-mono">
            <div className="flex justify-between">
              <span className="text-mutedText">Device:</span>
              <span>{health?.scientific_subsystems?.quantum_simulation?.backend || "default.qubit"}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-mutedText">Mode:</span>
              <span>Exact Statevector (CPU)</span>
            </div>
            <div className="flex justify-between">
              <span className="text-mutedText">Weights:</span>
              <span>Fixed Reservoir (seed=42)</span>
            </div>
          </CardContent>
        </Card>

        <Card variant="default">
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span>Qiskit Aer Simulator</span>
              <Badge variant="sage" className="text-[9px]">BENCHMARK</Badge>
            </CardTitle>
            <CardDescription>Cross-framework comparison</CardDescription>
          </CardHeader>
          <CardContent className="text-[11px] space-y-1.5 font-mono">
            <div className="flex justify-between">
              <span className="text-mutedText">Device:</span>
              <span>AerSimulator(statevector)</span>
            </div>
            <div className="flex justify-between">
              <span className="text-mutedText">Mode:</span>
              <span>CPU Statevector</span>
            </div>
            <div className="flex justify-between">
              <span className="text-mutedText">Scope:</span>
              <span>/experiments/benchmark</span>
            </div>
          </CardContent>
        </Card>

        <Card variant="inset">
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span>Real QPU Hardware</span>
              <Badge variant="warning" className="text-[9px]">NOT CONFIGURED</Badge>
            </CardTitle>
            <CardDescription>IBM Quantum / IonQ / AWS Braket</CardDescription>
          </CardHeader>
          <CardContent className="text-[11px] space-y-2">
            <div className="flex items-center gap-1.5 font-mono text-mutedText">
              <ServerOff className="w-3.5 h-3.5 shrink-0" />
              <span>Zero QPU credentials provisioned</span>
            </div>
            <p className="text-[10px] text-secondaryText leading-relaxed">
              Requires `qiskit-ibm-runtime` or `amazon-braket-sdk`, authenticated provider tokens, async job polling, and ZNE error mitigation.
            </p>
          </CardContent>
        </Card>
      </div>

      {/* 2. Circuit Topology & Configuration */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <Card variant="default" className="lg:col-span-4">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Cpu className="w-4 h-4 text-[#526a4e] dark:text-[#8fa28a]" />
              Simulator Configuration
            </CardTitle>
            <CardDescription>Supported CPU statevector parameters</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-1.5">
              <label className="text-[11px] font-mono text-secondaryText">Simulator Engine</label>
              <div className="grid grid-cols-2 gap-2">
                <Button
                  type="button"
                  size="sm"
                  variant={backendChoice === "pennylane" ? "default" : "outline"}
                  onClick={() => setBackendChoice("pennylane")}
                >
                  PennyLane
                </Button>
                <Button
                  type="button"
                  size="sm"
                  variant={backendChoice === "qiskit" ? "default" : "outline"}
                  onClick={() => setBackendChoice("qiskit")}
                >
                  Qiskit Aer
                </Button>
              </div>
            </div>

            <div className="space-y-1.5">
              <label className="text-[11px] font-mono text-secondaryText">Qubit Register</label>
              <div className="grid grid-cols-2 gap-2">
                <Button
                  type="button"
                  size="sm"
                  variant={qubits === 4 ? "default" : "outline"}
                  onClick={() => setQubits(4)}
                >
                  4 Qubits (d=4)
                </Button>
                <Button
                  type="button"
                  size="sm"
                  variant={qubits === 8 ? "default" : "outline"}
                  onClick={() => setQubits(8)}
                >
                  8 Qubits (d=8)
                </Button>
              </div>
            </div>

            <div className="space-y-1 text-[11px] font-mono surface-inset rounded-sm p-2.5">
              <div className="flex justify-between">
                <span className="text-mutedText">Encoding:</span>
                <span>Calibrated arctan RY</span>
              </div>
              <div className="flex justify-between">
                <span className="text-mutedText">Ansatz:</span>
                <span>StronglyEntangling</span>
              </div>
              <div className="flex justify-between">
                <span className="text-mutedText">Layers:</span>
                <span>{layers}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-mutedText">Observable:</span>
                <span>Pauli-Z ⟨Z₀…Z_{qubits - 1}⟩</span>
              </div>
            </div>

            <Button
              onClick={runSimulatorBenchmark}
              loading={runningBenchmark}
              className="w-full gap-1.5"
            >
              <Play className="w-3.5 h-3.5" />
              <span>Run Live {qubits}-Qubit Benchmark</span>
            </Button>
          </CardContent>
        </Card>

        {/* Circuit Wire Diagram */}
        <Card variant="liquid" className="lg:col-span-8">
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span className="flex items-center gap-2">
                <Atom className="w-4 h-4 text-[#526a4e] dark:text-[#8fa28a]" />
                {qubits}-Qubit Variational Circuit Topology ({backendChoice === "pennylane" ? "PennyLane" : "Qiskit Aer"})
              </span>
              <Badge variant="mono">Depth: {layers} Layers</Badge>
            </CardTitle>
            <CardDescription>
              PCA latent vector x ∈ ℝ^{qubits} → θᵢ = arctan(xᵢ) → Entangling Layers → Pauli-Z Expectation
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3 overflow-x-auto">
            <div className="min-w-[480px] space-y-2 py-2">
              {Array.from({ length: qubits }).map((_, qIdx) => (
                <div key={qIdx} className="flex items-center gap-2 text-[11px] font-mono">
                  <span className="w-10 text-mutedText shrink-0">|0⟩ q{qIdx}</span>
                  <div className="flex-1 h-px bg-borderStrong relative flex items-center justify-around">
                    <span className="px-2 py-0.5 rounded-xs surface-solid text-[10px] text-primaryText">
                      RY(θ{qIdx})
                    </span>
                    <span className="px-2 py-0.5 rounded-xs bg-[#edf3eb] dark:bg-[#8fa28a]/20 border border-[#8fa28a]/40 text-[10px] text-[#2c4a27] dark:text-[#c7d3c0]">
                      U₃(L1) + CNOT
                    </span>
                    <span className="px-2 py-0.5 rounded-xs bg-[#edf3eb] dark:bg-[#8fa28a]/20 border border-[#8fa28a]/40 text-[10px] text-[#2c4a27] dark:text-[#c7d3c0]">
                      U₃(L2) + CNOT
                    </span>
                    <span className="px-2 py-0.5 rounded-xs bg-[#fdf8ee] dark:bg-[#c8a96b]/15 border border-[#c8a96b]/40 text-[10px] text-[#8c6721] dark:text-[#c8a96b]">
                      ⟨Z{qIdx}⟩
                    </span>
                  </div>
                </div>
              ))}
            </div>

            {benchmarkResult && (
              <div className="surface-solid rounded-md p-3 text-xs space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-primaryText">Live Simulator Benchmark Output</span>
                  <Badge variant="sage">d={qubits} • CPU Statevector</Badge>
                </div>
                <pre className="text-[10px] font-mono text-secondaryText overflow-x-auto max-h-44">
                  {JSON.stringify(benchmarkResult.models || benchmarkResult, null, 2)}
                </pre>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* 3. Recorded Simulator Execution History */}
      <div className="space-y-2">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-primaryText flex items-center gap-2">
          <Clock className="w-3.5 h-3.5 text-mutedText" />
          Recorded Quantum Job Provenance
        </h2>
        {records.length > 0 ? (
          <Card>
            <CardContent className="p-0 overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Analysis / Job Ref</TableHead>
                    <TableHead>Backend Type</TableHead>
                    <TableHead>Qubits</TableHead>
                    <TableHead>Shots</TableHead>
                    <TableHead>Execution (ms)</TableHead>
                    <TableHead>Status</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {records.slice(0, 10).map((r) => (
                    <TableRow key={r.id}>
                      <TableCell className="font-mono text-[11px]">{r.id}</TableCell>
                      <TableCell className="font-mono text-[11px]">simulator (default.qubit)</TableCell>
                      <TableCell className="font-mono text-[11px]">d={r.targetDim}</TableCell>
                      <TableCell className="font-mono text-[11px]">statevector</TableCell>
                      <TableCell className="font-mono text-[11px]">{r.quantumExecutionMs?.toFixed(2) ?? "0.00"}</TableCell>
                      <TableCell>
                        <Badge variant="sage" className="text-[10px]">COMPLETED</Badge>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        ) : (
          <EmptyState
            icon={<Activity className="w-5 h-5" />}
            title="No Quantum Jobs Recorded Yet"
            description="Execute an image analysis or run the live simulator benchmark above to record quantum circuit execution provenance."
          />
        )}
      </div>

      <Card variant="inset" className="p-3 flex items-start gap-2 text-[11px] text-mutedText">
        <Info className="w-4 h-4 shrink-0 mt-0.5" />
        <span>
          Scientific Transparency: Current live inference uses fixed-weight quantum reservoir parameters (seed=42) on CPU simulators. No real QPU hardware is connected.
        </span>
      </Card>
    </div>
  );
}
