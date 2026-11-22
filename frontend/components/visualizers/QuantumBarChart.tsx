"use client";

import React, { useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ReferenceLine,
  ResponsiveContainer,
  Cell,
} from "recharts";
import { BarChart3, Table as TableIcon } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

interface QuantumBarChartProps {
  observables: string[];
  expectationValues: number[];
  executionTimeMs?: number;
}

export const QuantumBarChart: React.FC<QuantumBarChartProps> = ({
  observables,
  expectationValues,
  executionTimeMs,
}) => {
  const [viewMode, setViewMode] = useState<"chart" | "table">("chart");

  const data = observables.map((obs, idx) => ({
    name: `⟨${obs}⟩`,
    wire: `Qubit ${idx}`,
    obsName: obs,
    value: expectationValues[idx] !== undefined ? expectationValues[idx] : 0,
  }));

  return (
    <div className="w-full bg-surface border border-borderSubtle rounded-md p-4 sm:p-5 shadow-sm space-y-3">
      {/* Header Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-3 border-b border-borderSubtle gap-2">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-[10px] font-mono uppercase tracking-wider text-[#8fa28a] font-bold">
              OBSERVABLE SPECTRUM
            </span>
            <span className="text-borderStrong">•</span>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-primaryText">
              Quantum Expectation Spectrum ⟨Zᵢ⟩
            </h3>
          </div>
          <p className="text-[11px] text-mutedText mt-0.5">
            Pauli-Z Observable Projections on Variational Statevector in [-1.0, +1.0]
          </p>
        </div>

        <div className="flex items-center gap-2">
          {executionTimeMs !== undefined && (
            <Badge variant="mono" className="text-[10px]">
              Simulated: {executionTimeMs.toFixed(1)}ms
            </Badge>
          )}

          {/* Accessible View Mode Toggle */}
          <div className="inline-flex rounded-sm border border-borderStrong p-0.5 bg-subtle text-[11px]">
            <button
              type="button"
              onClick={() => setViewMode("chart")}
              className={`px-2 py-0.5 rounded-xs transition-colors flex items-center gap-1 cursor-pointer ${
                viewMode === "chart"
                  ? "bg-surface font-semibold text-primaryText shadow-xs"
                  : "text-mutedText hover:text-primaryText"
              }`}
              title="Show Bar Chart View"
            >
              <BarChart3 className="w-3 h-3" />
              <span>Chart</span>
            </button>
            <button
              type="button"
              onClick={() => setViewMode("table")}
              className={`px-2 py-0.5 rounded-xs transition-colors flex items-center gap-1 cursor-pointer ${
                viewMode === "table"
                  ? "bg-surface font-semibold text-primaryText shadow-xs"
                  : "text-mutedText hover:text-primaryText"
              }`}
              title="Show Accessible Table Alternative"
            >
              <TableIcon className="w-3 h-3" />
              <span>Table</span>
            </button>
          </div>
        </div>
      </div>

      {/* Chart View */}
      {viewMode === "chart" ? (
        <div className="h-60 w-full pt-2">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={data}
              margin={{ top: 15, right: 20, left: -15, bottom: 5 }}
            >
              <XAxis
                dataKey="name"
                stroke="var(--text-muted)"
                fontSize={11}
                tickLine={false}
                fontFamily="monospace"
              />
              <YAxis
                domain={[-1.0, 1.0]}
                ticks={[-1.0, -0.5, 0, 0.5, 1.0]}
                stroke="var(--text-muted)"
                fontSize={10}
                tickLine={false}
                fontFamily="monospace"
              />
              <Tooltip
                content={({ active, payload }) => {
                  if (active && payload && payload.length) {
                    const item = payload[0].payload;
                    return (
                      <div className="bg-surface border border-borderStrong p-2 rounded-sm shadow-md text-xs font-mono text-primaryText">
                        <p className="font-semibold text-secondaryText">{item.wire} ({item.name})</p>
                        <p
                          className="mt-1 font-bold"
                          style={{ color: item.value >= 0 ? "#8FA28A" : "#C8A96B" }}
                        >
                          ⟨Z⟩ = {item.value.toFixed(5)}
                        </p>
                      </div>
                    );
                  }
                  return null;
                }}
              />
              <ReferenceLine y={0} stroke="#8FA28A" strokeOpacity={0.35} strokeDasharray="3 3" />
              <Bar dataKey="value" radius={[2, 2, 2, 2]}>
                {data.map((entry, index) => (
                  <Cell
                    key={`cell-${index}`}
                    fill={entry.value >= 0 ? "#8FA28A" : "#C8A96B"}
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      ) : (
        /* Accessible Table Alternative */
        <div className="overflow-x-auto border border-borderSubtle rounded-sm">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-subtle text-[11px] text-mutedText border-b border-borderSubtle uppercase">
              <tr>
                <th className="p-2 px-3">Wire</th>
                <th className="p-2 px-3">Observable</th>
                <th className="p-2 px-3">Expectation ⟨Z⟩</th>
                <th className="p-2 px-3">Polarity</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-borderSubtle/60 text-secondaryText">
              {data.map((row, idx) => (
                <tr key={idx} className="hover:bg-subtle/40">
                  <td className="p-2 px-3 font-semibold text-primaryText">{row.wire}</td>
                  <td className="p-2 px-3">{row.name}</td>
                  <td
                    className="p-2 px-3 font-bold"
                    style={{ color: row.value >= 0 ? "#8FA28A" : "#C8A96B" }}
                  >
                    {row.value.toFixed(6)}
                  </td>
                  <td className="p-2 px-3 text-[11px]">
                    {row.value >= 0 ? "+ Ground Bias" : "− Excited Bias"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Summary Footer Bar */}
      <div className="pt-2 border-t border-borderSubtle flex flex-wrap items-center justify-between gap-3 text-[10px] font-mono text-mutedText">
        <div className="flex items-center gap-3">
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-2xs bg-[#8FA28A] inline-block" />
            <span>Positive Polarization (⟨Z⟩ ≥ 0)</span>
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-2xs bg-[#C8A96B] inline-block" />
            <span>Negative Polarization (⟨Z⟩ &lt; 0)</span>
          </span>
        </div>
        <span>Registers: {data.length} Qubits</span>
      </div>
    </div>
  );
};
