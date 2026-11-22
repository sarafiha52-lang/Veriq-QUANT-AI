# Q-Veritas — Liquid Morphism & Fluid Design System

**Document Identifier:** QV-DESIGN-SYSTEM-002  
**Date:** November 12, 2026  
**Target:** Next.js 14 App Router (`frontend/`)

---

## 1. Official Color Palette (Mandatory & Preserved)

| Token Name | Hex Value | Role (Light / Dark) |
|---|---|---|
| **Sage** | `#8FA28A` | Primary accent, active focus rings, simulator operational badges |
| **Soft Sage** | `#C7D3C0` | Strong borders (light), secondary text & specular highlights (dark) |
| **Warm Ivory** | `#F7F4ED` | Primary canvas (light), primary text (dark) |
| **Muted Gold** | `#C8A96B` | Selective highlight, warning/inconclusive badges, calibration alerts |
| **Deep Forest** | `#151914` | Primary text (light), primary canvas (dark) |
| **Dark Surface** | `#1F251E` | Elevated workstation panels (dark) |

---

## 2. Selective Liquid Morphism Surface Hierarchy

Defined in `frontend/app/globals.css` and exposed via `Card` variants in `frontend/components/ui/card.tsx`:

- **`surface-solid` (`variant="default"`):** Opaque `#FFFFFF` (light) / `#1F251E` (dark). Used for data-heavy tables, forms, and dense technical metrics where legibility is paramount.
- **`surface-liquid` (`variant="liquid"`):** Translucent frosted glass (`rgba(255,255,255,0.72)` / `rgba(31,37,30,0.74)`), `backdrop-filter: blur(14px) saturate(140%)`, optical specular top highlight, and soft shadow. Used selectively for hero cards, quantum circuit panels, and dialogs.
- **`surface-liquid-nav`:** Translucent navigation bar and collapsible sidebar rail (`backdrop-filter: blur(16px)`).
- **`surface-translucent` (`variant="translucent"`):** Subtle frosted layer (`blur(10px)`) used for `PageHeader`, filter bars, and empty states.
- **`surface-inset` (`variant="inset"`):** Recessed neutral surface (`#EDEAE0` / `#192018`) for metadata chips and technical sub-panels.
- **`surface-warning` (`variant="warning"`):** Amber/gold-tinted alert surface for DB fallback notices and untrained-checkpoint disclosures.

---

## 3. Typography & Accessibility

- **Sans:** `Inter` (`--font-inter`) for clean scientific headings and body copy.
- **Mono:** `JetBrains Mono` (`--font-mono`) for UUIDs, hashes, qubit dimensions, execution timings, and backend identifiers.
- **Reduced Motion:** `@media (prefers-reduced-motion: reduce)` collapses transitions and animations to `0.01ms`.
