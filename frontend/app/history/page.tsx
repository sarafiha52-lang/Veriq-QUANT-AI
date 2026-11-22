"use client";

import React, { useMemo, useState } from "react";
import Link from "next/link";
import { Clock, Trash2, Search, ArrowRight, AlertTriangle } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { PageHeader } from "@/components/ui/page-header";
import { EmptyState, LoadingState } from "@/components/ui/empty-state";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";
import { useHistory } from "@/context/HistoryContext";
import { useToast } from "@/components/ui/toast";

const PAGE_SIZE = 10;

export default function HistoryPage() {
  const { records, persistenceMode, clearHistory, removeRecord } = useHistory();
  const { pushToast } = useToast();

  const [searchTerm, setSearchTerm] = useState("");
  const [mediaFilter, setMediaFilter] = useState<"all" | "image" | "video">("all");
  const [sortBy, setSortBy] = useState<"newest" | "oldest" | "anomaly">("newest");
  const [page, setPage] = useState(1);
  const [deleteTargetId, setDeleteTargetId] = useState<string | null>(null);

  const filtered = useMemo(() => {
    const q = searchTerm.trim().toLowerCase();
    const list = records.filter((r) => {
      const matchesMedia = mediaFilter === "all" || r.mediaType === mediaFilter;
      const matchesSearch =
        !q ||
        r.fileName.toLowerCase().includes(q) ||
        r.id.toLowerCase().includes(q) ||
        r.classificationLabel.toLowerCase().includes(q);
      return matchesMedia && matchesSearch;
    });

    return [...list].sort((a, b) => {
      if (sortBy === "oldest") {
        return new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime();
      }
      if (sortBy === "anomaly") {
        return (b.anomalyScore || 0) - (a.anomalyScore || 0);
      }
      return new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime();
    });
  }, [records, searchTerm, mediaFilter, sortBy]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const currentPage = Math.min(page, totalPages);
  const pageItems = filtered.slice((currentPage - 1) * PAGE_SIZE, currentPage * PAGE_SIZE);

  const confirmDelete = () => {
    if (!deleteTargetId) return;
    removeRecord(deleteTargetId);
    setDeleteTargetId(null);
    pushToast("Analysis record removed from ledger.", "info");
  };

  return (
    <div className="space-y-5">
      <PageHeader
        title="Analysis History & Audit Ledger"
        subtitle="Deterministic record of ViT-B/16 representations, PCA projections, and PennyLane VQC expectation values."
        breadcrumbs={[{ label: "Overview", href: "/" }, { label: "Analysis History" }]}
        badges={
          <>
            <Badge variant="mono">{records.length} TOTAL SAMPLES</Badge>
            <Badge variant={persistenceMode === "mongodb" ? "sage" : "gold"}>
              {persistenceMode === "mongodb"
                ? "MONGODB PERSISTED"
                : persistenceMode === "loading"
                ? "CHECKING PERSISTENCE..."
                : "LOCAL BROWSER FALLBACK (UNPERSISTED)"}
            </Badge>
          </>
        }
        actions={
          <>
            {records.length > 0 && persistenceMode === "local_fallback" && (
              <Button
                variant="outline"
                size="sm"
                onClick={() => {
                  clearHistory();
                  pushToast("Cleared local browser fallback records.", "info");
                }}
                className="text-red-600 dark:text-red-400 border-red-200 dark:border-red-900/40"
              >
                <Trash2 className="w-3.5 h-3.5 mr-1" />
                Clear Local Cache
              </Button>
            )}
            <Link href="/analyze">
              <Button variant="default" size="sm">
                New Media Analysis
              </Button>
            </Link>
          </>
        }
      />

      {persistenceMode === "local_fallback" && (
        <Card variant="warning" className="px-4 py-2.5 flex items-center gap-2.5 text-xs">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>
            MongoDB is currently disconnected. Any records shown below come from your browser&apos;s local cache and are <strong>not</strong> persisted on the server.
          </span>
        </Card>
      )}

      {/* Search, Filter & Sort Controls */}
      {records.length > 0 && (
        <Card variant="translucent" className="p-3 flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5 justify-between">
          <div className="relative flex-1 max-w-sm">
            <Search className="w-3.5 h-3.5 text-mutedText absolute left-2.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Filter by filename, UUID, or verdict..."
              value={searchTerm}
              onChange={(e) => {
                setSearchTerm(e.target.value);
                setPage(1);
              }}
              className="w-full h-8 pl-8 pr-3 text-xs rounded-sm bg-surface border border-borderStrong text-primaryText placeholder:text-mutedText focus:outline-none focus:ring-2 focus:ring-[#8fa28a]"
            />
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <select
              aria-label="Filter by media type"
              value={mediaFilter}
              onChange={(e) => {
                setMediaFilter(e.target.value as "all" | "image" | "video");
                setPage(1);
              }}
              className="h-8 px-2.5 text-xs rounded-sm bg-surface border border-borderStrong text-primaryText font-mono"
            >
              <option value="all">All Media</option>
              <option value="image">Images Only</option>
              <option value="video">Videos Only</option>
            </select>

            <select
              aria-label="Sort order"
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as "newest" | "oldest" | "anomaly")}
              className="h-8 px-2.5 text-xs rounded-sm bg-surface border border-borderStrong text-primaryText font-mono"
            >
              <option value="newest">Newest First</option>
              <option value="oldest">Oldest First</option>
              <option value="anomaly">Highest Anomaly</option>
            </select>
          </div>
        </Card>
      )}

      {/* Ledger Table */}
      {persistenceMode === "loading" ? (
        <LoadingState label="Synchronizing analysis ledger..." />
      ) : pageItems.length > 0 ? (
        <Card>
          <CardContent className="p-0 overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Timestamp</TableHead>
                  <TableHead>Analysis ID</TableHead>
                  <TableHead>File Name</TableHead>
                  <TableHead>Media</TableHead>
                  <TableHead>Register</TableHead>
                  <TableHead>Mahalanobis</TableHead>
                  <TableHead>Anomaly</TableHead>
                  <TableHead>Verdict</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {pageItems.map((rec) => (
                  <TableRow key={rec.id}>
                    <TableCell className="font-mono text-[11px] text-mutedText whitespace-nowrap">
                      {new Date(rec.timestamp).toLocaleString()}
                    </TableCell>
                    <TableCell className="font-mono text-[10px] text-mutedText max-w-[110px] truncate" title={rec.id}>
                      {rec.id}
                    </TableCell>
                    <TableCell className="font-medium text-primaryText max-w-[160px] truncate" title={rec.fileName}>
                      {rec.fileName}
                    </TableCell>
                    <TableCell className="font-mono text-[11px] uppercase">{rec.mediaType}</TableCell>
                    <TableCell className="font-mono text-[11px]">d={rec.targetDim}</TableCell>
                    <TableCell className="font-mono text-[11px]">
                      {rec.mahalanobisDistance?.toFixed(3) ?? "N/A"}
                    </TableCell>
                    <TableCell className="font-mono text-[11px]">
                      {rec.anomalyScore?.toFixed(3) ?? "N/A"}
                    </TableCell>
                    <TableCell>
                      <Badge variant="gold" className="text-[10px]">
                        {rec.classificationLabel}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-right whitespace-nowrap">
                      <div className="inline-flex items-center gap-1">
                        <Link href={`/report/${encodeURIComponent(rec.id)}`}>
                          <Button variant="ghost" size="sm" className="h-7 text-[11px] gap-1">
                            <span>Report</span>
                            <ArrowRight className="w-3 h-3" />
                          </Button>
                        </Link>
                        <Button
                          variant="ghost"
                          size="iconSm"
                          onClick={() => setDeleteTargetId(rec.id)}
                          aria-label={`Delete ${rec.fileName}`}
                          className="text-red-600 dark:text-red-400"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </Button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>

          {totalPages > 1 && (
            <div className="px-4 py-2.5 border-t border-borderSubtle flex items-center justify-between text-[11px] font-mono text-mutedText">
              <span>
                Page {currentPage} of {totalPages} ({filtered.length} matching records)
              </span>
              <div className="flex items-center gap-1.5">
                <Button
                  variant="outline"
                  size="sm"
                  disabled={currentPage <= 1}
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                >
                  Previous
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  disabled={currentPage >= totalPages}
                  onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                >
                  Next
                </Button>
              </div>
            </div>
          )}
        </Card>
      ) : (
        <EmptyState
          icon={<Clock className="w-5 h-5" />}
          title="Audit Ledger Empty"
          description="No matching forensic analysis records were found. Execute an image or video analysis to record deterministic measurements."
          action={
            <Link href="/analyze">
              <Button size="sm">Run First Analysis</Button>
            </Link>
          }
        />
      )}

      {/* Delete Confirmation Dialog */}
      <Dialog open={Boolean(deleteTargetId)} onOpenChange={(open) => !open && setDeleteTargetId(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Confirm Record Deletion</DialogTitle>
            <DialogDescription>
              This will permanently remove analysis record <span className="font-mono">{deleteTargetId}</span> from your ledger.
            </DialogDescription>
          </DialogHeader>
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="outline" size="sm" onClick={() => setDeleteTargetId(null)}>
              Cancel
            </Button>
            <Button variant="danger" size="sm" onClick={confirmDelete}>
              Delete Record
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
