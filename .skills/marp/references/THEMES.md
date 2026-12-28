# Marp Bespoke Slide Themes & Overflow Budgets

Keep 16:9 slides clean and readable: target **<= 70 words**, **<= 5 bullets**, and **<= 14 code lines** per slide. Use `scripts/marp_lint.py` before exporting PDF/PPTX/HTML.

---

## 1. `executive-dark` (Navy Slate + Cyan Accent)

```css
/* @theme executive-dark */
section {
  background: radial-gradient(circle at top right, #0e1e36, #060b16 60%);
  color: #e2e8f0;
  font-family: system-ui, -apple-system, sans-serif;
  padding: 56px 72px;
}
h1 { color: #22d3ee; font-size: 2.3em; }
h2 { color: #f8fafc; border-bottom: 2px solid #22d3ee44; padding-bottom: 0.25em; }
```

## 2. `swiss-editorial` (High-Contrast Light + Hairline Grid)

```css
/* @theme swiss-editorial */
section {
  background: #f8fafc;
  color: #0f172a;
  font-family: "Inter", system-ui, sans-serif;
  padding: 56px 76px;
}
h1 { color: #0284c7; letter-spacing: -0.02em; }
h2 { color: #0f172a; border-left: 5px solid #0284c7; padding-left: 16px; }
```

## 3. `terminal-mono` (Obsidian Green Monospace Engineering Deck)

```css
/* @theme terminal-mono */
section {
  background: #050a07;
  color: #d1fae5;
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
  padding: 52px 68px;
}
h1, h2 { color: #10b981; }
code { background: #0d1f16; padding: 2px 6px; border-radius: 4px; }
```

## 4. `investor-clean` (Crisp White + KPI Cards)

```css
/* @theme investor-clean */
section {
  background: #ffffff;
  color: #111827;
  font-family: system-ui, -apple-system, sans-serif;
  padding: 56px 76px;
}
h1 { color: #2563eb; }
.kpi { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-top: 24px; }
.kpi > div { background: #f1f5f9; border-radius: 12px; padding: 20px; border: 1px solid #e2e8f0; }
```
