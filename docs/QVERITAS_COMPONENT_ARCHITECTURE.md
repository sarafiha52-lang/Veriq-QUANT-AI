# Q-Veritas — Component Architecture Specification

**Document Identifier:** QV-COMP-ARCH-002  
**Date:** November 12, 2026  

---

## 1. Global Shell Components (`frontend/components/layout/`)

- **`AppShell.tsx`:** Coordinates the sticky liquid header, collapsible fixed sidebar rail, dynamic content viewport, and fixed hardware telemetry footer. Manages mobile drawer visibility state.
- **`Sidebar.tsx`:** Fixed left rail (250px on desktop) structured into 4 client-demanded groupings:
  - `WORKSPACE`: Overview, Image Forensics, Video Forensics, Analysis History.
  - `RESEARCH`: Quantum Workstation, Model Comparison, Experiments.
  - `RESOURCES`: Datasets, Model Registry, Research Reports.
  - `SYSTEM`: Settings.
- **`TopHeader.tsx`:** Liquid translucent navigation bar featuring active breadcrumbs, real-time `/api/health` status pills, MongoDB connectivity badge, researcher authentication trigger, and accessible Light/Dark theme switcher.
- **`TelemetryFooter.tsx`:** Bottom telemetry ribbon displaying compute device, active threads, free RAM, and quantum simulation engine.

---

## 2. Shared Scientific UI Primitives (`frontend/components/ui/`)

- **`Card.tsx` (`card.tsx`):** Core container supporting 7 semantic variants:
  - `default`: Solid opaque surface for data tables and dense readouts.
  - `liquid`: Frosted glass panel with specular inner highlight.
  - `translucent`: Subtle frosted glass for headers and filter toolbars.
  - `elevated`: Layered card with deep ambient shadow.
  - `inset`: Recessed neutral fill for metadata pills.
  - `subtle`: Low-contrast background for secondary tools.
  - `warning`: Amber/gold-tinted container for alerts.
- **`PageHeader.tsx`:** Standardized workstation header providing breadcrumbs, primary title, subtitle, status badges, and action button slots.
- **`MetricCard.tsx`:** Precision KPI card displaying label, formatted value, accent ring, icon, and contextual hint.
- **`EmptyState.tsx`, `LoadingState.tsx`, `ErrorState.tsx`:** Deterministic empty, loading, and warning state presentations.
- **`Dialog.tsx`:** Accessible modal system with liquid morphism backdrop blur and escape/click-outside dismissal.
- **`Toast.tsx`:** Non-blocking floating notifications powered by React Context (`useToast()`).

---

## 3. Specialized Forensics & Quantum Visualizers

- **`QuantumHeroVisual.tsx`:** Custom SVG visualizer featuring concentric orbital paths, fluid organic wave paths in Sage and Gold gradients, satellite entanglement nodes, and mathematical manifold coordinates.
- **`PipelineFlowVisualizer.tsx`:** 5-stage interactive forensic pipeline diagram tracking execution state across Media Input, ViT-B/16, PCA, VQC Simulator, and Forensic Output.
- **`QuantumBarChart.tsx`:** Pauli-Z expectation value bar visualizer measuring observables $\langle Z_i \rangle \in [-1, 1]$.
- **`TensorTraceViewer.tsx`:** Sparkline and activation distribution viewer for classical ViT latent embeddings.
