"""
Project Q-Veritas: Favicon & Quantum 'Q' Icon Generator
Generates:
1. Vector SVG (app/icon.svg and public/icon.svg)
2. High-res ICO containing 16x16, 32x32, 48x48, 64x64 (app/favicon.ico and public/favicon.ico)
3. Apple touch icon 180x180 (app/apple-icon.png and public/apple-icon.png)
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT_DIR / "frontend"
APP_DIR = FRONTEND_DIR / "app"
PUBLIC_DIR = FRONTEND_DIR / "public"

APP_DIR.mkdir(parents=True, exist_ok=True)
PUBLIC_DIR.mkdir(parents=True, exist_ok=True)

# 1. High-Quality Quantum "Q" SVG Definition
SVG_CONTENT = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="100%" height="100%">
  <defs>
    <!-- Background Dark Shield -->
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0B0F17" />
      <stop offset="100%" stop-color="#111827" />
    </linearGradient>

    <!-- Quantum Q Primary Gradient -->
    <linearGradient id="qGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38BDF8" />
      <stop offset="45%" stop-color="#6366F1" />
      <stop offset="100%" stop-color="#A855F7" />
    </linearGradient>

    <!-- Orbital Ring Gradient -->
    <linearGradient id="orbitGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.85" />
      <stop offset="50%" stop-color="#818CF8" stop-opacity="0.30" />
      <stop offset="100%" stop-color="#C084FC" stop-opacity="0.85" />
    </linearGradient>

    <!-- Tail Accent Gradient -->
    <linearGradient id="tailGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#6366F1" />
      <stop offset="60%" stop-color="#8B5CF6" />
      <stop offset="100%" stop-color="#EC4899" />
    </linearGradient>

    <!-- Soft Glow Filter -->
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="14" result="blur" />
      <feComposite in="SourceGraphic" in2="blur" operator="over" />
    </filter>
  </defs>

  <!-- Base Cyber Container with rounded squircle -->
  <rect x="20" y="20" width="472" height="472" rx="112" ry="112" fill="url(#bgGrad)" stroke="#1F2937" stroke-width="8" />

  <!-- Outer Quantum Halo -->
  <circle cx="236" cy="236" r="142" fill="none" stroke="url(#qGrad)" stroke-width="48" opacity="0.35" filter="url(#glow)" />

  <!-- Crossed Atomic Orbital Superposition Tracks -->
  <ellipse cx="236" cy="236" rx="105" ry="38" fill="none" stroke="url(#orbitGrad)" stroke-width="5" transform="rotate(-35 236 236)" />
  <ellipse cx="236" cy="236" rx="105" ry="38" fill="none" stroke="url(#orbitGrad)" stroke-width="5" transform="rotate(35 236 236)" />

  <!-- Quantum Nucleus / Singularity Core -->
  <circle cx="236" cy="236" r="22" fill="#38BDF8" filter="url(#glow)" />
  <circle cx="236" cy="236" r="13" fill="#FFFFFF" />

  <!-- Main Q Torus Ring -->
  <circle cx="236" cy="236" r="142" fill="none" stroke="url(#qGrad)" stroke-width="46" stroke-linecap="round" />

  <!-- Dynamic Q Quantum Beam Tail -->
  <path d="M 310 310 L 426 426" stroke="url(#tailGrad)" stroke-width="48" stroke-linecap="round" />

  <!-- Quantum Superposition Nodes / Entangled Particles -->
  <circle cx="236" cy="94" r="14" fill="#FFFFFF" stroke="#38BDF8" stroke-width="4" filter="url(#glow)" />
  <circle cx="94" cy="236" r="11" fill="#38BDF8" />
  <circle cx="426" cy="426" r="18" fill="#EC4899" stroke="#FFFFFF" stroke-width="4" filter="url(#glow)" />
</svg>
"""

# Write SVG files
(PUBLIC_DIR / "icon.svg").write_text(SVG_CONTENT.strip(), encoding="utf-8")
(APP_DIR / "icon.svg").write_text(SVG_CONTENT.strip(), encoding="utf-8")
print("Written SVG icons to public/icon.svg and app/icon.svg")


# 2. Render Pixel-Perfect Anti-Aliased Raster for ICO and PNG
# Render at 1024x1024 supersampling
SIZE = 1024
canvas = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
draw = ImageDraw.Draw(canvas)

# Background squircle
pad = 40
corner_radius = 240
# Draw dark rounded rectangle
draw.rounded_rectangle(
    [pad, pad, SIZE - pad, SIZE - pad],
    radius=corner_radius,
    fill=(11, 15, 23, 255),
    outline=(31, 41, 55, 255),
    width=16,
)

# Q center and dimensions at 1024 scale
cx, cy = 472, 472
r_outer = 284
stroke_width = 92

# Subtle glow
glow_canvas = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
glow_draw = ImageDraw.Draw(glow_canvas)
glow_draw.ellipse(
    [cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer],
    outline=(56, 189, 248, 120),
    width=stroke_width + 30,
)
glow_canvas = glow_canvas.filter(ImageFilter.GaussianBlur(radius=25))
canvas = Image.alpha_composite(canvas, glow_canvas)
draw = ImageDraw.Draw(canvas)

# Atomic orbital ellipses
for angle in (-35, 35):
    orbit = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    o_draw = ImageDraw.Draw(orbit)
    rx, ry = 210, 76
    o_draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=(56, 189, 248, 140), width=10)
    orbit = orbit.rotate(angle, resample=Image.Resampling.BICUBIC, center=(cx, cy))
    canvas = Image.alpha_composite(canvas, orbit)

draw = ImageDraw.Draw(canvas)

# Main Q Ring: draw segmented gradient or smooth multi-layer ring
steps = 360
for deg in range(steps):
    rad = math.radians(deg)
    # interpolate color from Sky Blue (56, 189, 248) to Indigo (99, 102, 241) to Purple (168, 85, 247)
    t = deg / 360.0
    if t < 0.5:
        sub_t = t * 2.0
        r = int(56 + sub_t * (99 - 56))
        g = int(189 + sub_t * (102 - 189))
        b = int(248 + sub_t * (241 - 248))
    else:
        sub_t = (t - 0.5) * 2.0
        r = int(99 + sub_t * (168 - 99))
        g = int(102 + sub_t * (85 - 102))
        b = int(241 + sub_t * (247 - 241))
    
    x1 = cx + (r_outer - stroke_width / 2) * math.cos(rad)
    y1 = cy + (r_outer - stroke_width / 2) * math.sin(rad)
    x2 = cx + (r_outer + stroke_width / 2) * math.cos(rad)
    y2 = cy + (r_outer + stroke_width / 2) * math.sin(rad)
    draw.line([x1, y1, x2, y2], fill=(r, g, b, 255), width=7)

# Q Tail (Angle 45 degrees downward-right)
# From (620, 620) to (852, 852)
tail_steps = 100
for i in range(tail_steps):
    t = i / tail_steps
    px = 620 + t * (852 - 620)
    py = 620 + t * (852 - 620)
    # Tail gradient: Indigo to Magenta
    r = int(99 + t * (236 - 99))
    g = int(102 + t * (72 - 102))
    b = int(241 + t * (153 - 241))
    draw.circle((px, py), radius=stroke_width // 2, fill=(r, g, b, 255))

# Central core nucleus
draw.circle((cx, cy), radius=48, fill=(56, 189, 248, 255))
draw.circle((cx, cy), radius=28, fill=(255, 255, 255, 255))

# Superposition node on top
draw.circle((cx, cy - r_outer), radius=32, fill=(255, 255, 255, 255))
draw.circle((cx, cy - r_outer), radius=22, fill=(56, 189, 248, 255))

# Particle on tail tip
draw.circle((852, 852), radius=38, fill=(236, 72, 153, 255))
draw.circle((852, 852), radius=24, fill=(255, 255, 255, 255))

# 3. Export Multi-Resolution ICO
ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64)]
ico_images = [canvas.resize(s, resample=Image.Resampling.LANCZOS) for s in ico_sizes]

ico_path_public = PUBLIC_DIR / "favicon.ico"
ico_path_app = APP_DIR / "favicon.ico"

# Save with all sizes embedded
ico_images[0].save(
    ico_path_public,
    format="ICO",
    sizes=ico_sizes,
    append_images=ico_images[1:],
)
ico_images[0].save(
    ico_path_app,
    format="ICO",
    sizes=ico_sizes,
    append_images=ico_images[1:],
)
print(f"Generated multi-res favicon.ico ({ico_sizes}) at public/ and app/")

# 4. Export Apple Touch & Web Icon PNG (180x180 and 512x512)
png_180 = canvas.resize((180, 180), resample=Image.Resampling.LANCZOS)
png_180.save(PUBLIC_DIR / "apple-touch-icon.png", format="PNG")
png_180.save(APP_DIR / "apple-icon.png", format="PNG")

png_512 = canvas.resize((512, 512), resample=Image.Resampling.LANCZOS)
png_512.save(PUBLIC_DIR / "icon-512.png", format="PNG")

print("All favicon and icon assets generated successfully!")
