# PROJECT Q-VERITAS — SCIENTIFIC DESIGN SYSTEM SPECIFICATION

**Document Identifier:** QV-DESIGN-SYS-001  
**Product:** Q-Veritas Hybrid Classical-Quantum Forensics Platform  
**Design Pattern:** Scholarly Archival Laboratory & Precision Botanical-Mineral Workbench  
**Signature Color Palette:**  
- `#8FA28A` — Mineral Sage Green (Primary Analytical Accent)  
- `#C7D3C0` — Pale Celadon Mist (Subtle Surfaces & Active Borders)  
- `#F7F4ED` — Warm Parchment Ivory (Canvas Background & Primary Text in Dark)  
- `#C8A96B` — Antique Ochre Gold (Verification Seal & Highlight Signal)  
**Version:** 1.2.0  
**Target Architecture:** Next.js 14, Tailwind CSS, Radix UI Primitives, Lucide Icons  
**Accessibility Compliance:** WCAG 2.1 AA & AAA (Minimum Measured Contrast: 4.64:1 up to 16.19:1)  

---

## 1. Design Philosophy & Visual Identity

The Project Q-Veritas interface rejects generic AI tropes (neon cyan, cyber-purple, glowing gradients, floating cards) in favor of a **Scholarly Scientific Laboratory** aesthetic. It evokes:
* Historical scientific journals and archival botanical/mineral taxonomy.
* Precision desktop laboratory apparatus (high information density with visual calm).
* Non-fatiguing warm surfaces for long research shifts under varying laboratory lighting conditions.

---

## 2. Signature 4-Color Palette Architecture

### 2.1 Core Palette Definition
```
┌────────────────────────────────────────────────────────┐
│  SIGNATURE COLOR PALETTE (CLIENT SPECIFICATION)        │
├───────────────┬────────────────────────────────────────┤
│  #8FA28A      │  Mineral Sage Green (Primary Accent)   │
│  #C7D3C0      │  Pale Celadon Mist (Surface / Borders) │
│  #F7F4ED      │  Warm Parchment Ivory (Canvas / Text)  │
│  #C8A96B      │  Antique Ochre Gold (Highlights / Seal)│
└───────────────┴────────────────────────────────────────┘
```

---

### 2.2 Light Theme Calibration (Parchment & Forest Slate)

| Token | Variable | HEX Value | Role & Usage | WCAG Measured Contrast Ratio |
| :--- | :--- | :--- | :--- | :--- |
| **Canvas** | `--bg-canvas` | `#F7F4ED` | Warm parchment application canvas | Baseline |
| **Surface** | `--bg-surface` | `#FFFFFF` | Pure alabaster card & panel elevation | High luminance step |
| **Subtle Inset** | `--bg-subtle` | `#EDEAE0` | Inset toolbars, code blocks, table heads | Subtle warm neutral |
| **Muted Fill** | `--bg-muted` | `#E4DFD2` | Hover fills & inactive toggle states | Non-distracting |
| **Hairline** | `--border-subtle`| `#E0DACF` | Hairline 1px panel boundaries | Subtle definition |
| **Active Border**| `--border-strong`| `#C7D3C0` | Pale Celadon active border focus | Client Signature `#C7D3C0` |
| **Primary Text** | `--text-primary` | `#1C261A` | Deep botanical forest slate | **14.25:1** vs Canvas (Exceeds AAA) |
| **Secondary Text**| `--text-secondary`| `#3D4F3A`| Muted moss charcoal labels | **8.04:1** vs Canvas (Exceeds AAA) |
| **Muted Meta** | `--text-muted` | `#5E745A` | Olive slate for timestamps & units | **4.64:1** vs Canvas (Passes AA) |
| **Primary Button**| `--accent-base` | `#526A4E` | Deep accessible sage button | **5.95:1** vs White text |
| **Active Nav Pill**| `--accent-subtle`| `#EDF3EB` | Soft mint tint for active sidebar item | Harmonious contrast |
| **Gold Highlight**| `--gold-base` | `#C8A96B` | Antique ochre seal & status highlights | Client Signature `#C8A96B` |

---

### 2.3 Dark Theme Calibration (Deep Botanical Slate & Celadon)

| Token | Variable | HEX Value | Role & Usage | WCAG Measured Contrast Ratio |
| :--- | :--- | :--- | :--- | :--- |
| **Canvas** | `--bg-canvas` | `#151914` | Deep organic botanical slate canvas | Dark matte non-black |
| **Surface** | `--bg-surface` | `#1F251E` | Workstation card & panel surfaces | Stepped luminance |
| **Subtle Inset** | `--bg-subtle` | `#192018` | Inset toolbars & table headers | Contrast definition |
| **Muted Fill** | `--bg-muted` | `#283226` | Button hover fill & active rows | Subtle organic grey |
| **Hairline** | `--border-subtle`| `#2D382B` | Hairline 1px dividers | Non-fatiguing |
| **Active Border**| `--border-strong`| `#42523F` | Celadon-slate border outlines | Distinct outline |
| **Primary Text** | `--text-primary` | `#F7F4ED` | Warm parchment text | **16.19:1** vs Canvas (Client `#F7F4ED`) |
| **Secondary Text**| `--text-secondary`| `#C7D3C0`| Pale celadon descriptors | **10.07:1** vs Surface (Client `#C7D3C0`) |
| **Muted Meta** | `--text-muted` | `#8FA28A` | Mineral sage hardware IDs & units | **5.74:1** vs Surface (Client `#8FA28A`) |
| **Primary Button**| `--accent-base` | `#8FA28A` | Mineral sage button with dark text | **5.74:1** vs `#151914` text |
| **Active Nav Pill**| `--accent-subtle`| `rgba(143,162,138,0.16)` | Sage tint pill background | Natural highlight |
| **Gold Highlight**| `--gold-base` | `#C8A96B` | Antique ochre badges & Pauli negative bars| **6.96:1** vs Surface (Client `#C8A96B`) |

---

## 3. Component Styling Decisions

### 3.1 Buttons & Interactive Controls
* **Primary Action:**
  - Light: `#526A4E` (deep sage) with `#F7F4ED` (warm parchment) text.
  - Dark: `#8FA28A` (mineral sage) with `#151914` (botanical slate) text.
* **Secondary / Gold Action:**
  - `#C8A96B` (antique ochre gold) with `#1C261A` text for verified exports and certificates.
* **Focus States:** High-visibility outline: `focus-visible:ring-2 focus-visible:ring-[#8FA28A]`.

### 3.2 Badges & Verdict Indicators
* **Verified Authentic / Verified Deterministic:** Pale celadon badge (`bg-[#edf3eb] text-[#2c4a27] border-[#c7d3c0]`).
* **Academic Disclaimer / Warning:** Sandstone gold badge (`bg-[#fdf8ee] text-[#8c6721] border-[#edd5a4]`).
* **Research Label:** Mineral sage badge (`text-[#8fa28a]`).

### 3.3 Data Visualization (Recharts)
* **Positive Expectation Values ($\langle Z_i \rangle \ge 0$):** `#8FA28A` (Mineral Sage Green).
* **Negative Expectation Values ($\langle Z_i \rangle < 0$):** `#C8A96B` (Antique Ochre Gold).
* **Zero Baseline:** Subtle dashed `#8FA28A` stroke at 40% opacity.
* **Interactive Tooltip:** Surface card with high-contrast font and colored values.

---

## 4. Typography & Spacing Rules

* **Sans Font:** `Inter`, `-apple-system`, `BlinkMacSystemFont`, `Segoe UI`, `sans-serif`.
* **Monospace Font:** `JetBrains Mono`, `Geist Mono`, `monospace` (reserved strictly for latent coordinates, Pauli expectations, hashes, dimensions, timings).
* **Grid:** 4px baseline increment (`4px`, `8px`, `12px`, `16px`, `20px`, `24px`).
* **Border Radii:** `rounded-sm` (4px) on buttons/inputs; `rounded-md` (6px) on cards and dialogs; `rounded-none` on hairlines.

---

## 5. Pre-Delivery Quality Checklist

- [x] **Client Colors Integrated:** `#8FA28A`, `#C7D3C0`, `#F7F4ED`, `#C8A96B` implemented directly in CSS tokens and Tailwind.
- [x] **Dual-Mode Contrast:** All light and dark combinations independently verified with WCAG contrast math (> 4.5:1).
- [x] **No Emojis:** Standardized 16px Lucide icons used exclusively.
- [x] **Zero Layout Shift:** Reserved space for asynchronous content and loading states.
- [x] **No AI Sci-Fi Tropes:** Zero neon purple/cyan gradients, glowing shadows, or artificial glassmorphism.
