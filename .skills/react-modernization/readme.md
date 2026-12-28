# React Modernization

**Version:** 3

**Target:** `.skills/react-modernization`

**Category:** Frontend & UI Design

**Keywords:** `react-modernization`, `react-19`, `react-server-components`, `server-actions`, `modernization`, `nextjs`, `state-management`, `react-compiler`, `react-suspense`, `shadcn-ui`, `radix-ui`, `heroui`, `framer-motion`, `react-migration`, `concurrent-rendering`, `typescript-react`, `react-audit`, `tailwind-v4`

## Description
Modern React 19 playbook, migration auditor (flagging deprecated forwardRef, defaultProps, propTypes, useEffect fetches), validations, Tailwind v4 tokens, and interactive Pattern Playground.

## Capabilities & Use Cases
* **React 19 Migration Auditor (`scripts/react_audit.py`):** Zero dependency scanner flagging deprecated `React.forwardRef`, removed `defaultProps`/`propTypes`, legacy `<Context.Provider>`, `useEffect` fetch waterfalls, manual memoization cleanup candidates for React Compiler, and `'use client'` boundary sprawl
* **Before/After Upgrade Reference (`references/REACT19_MIGRATION.md`):** Concise migration recipes for direct `ref` props, `<Context value={}>`, `useActionState`, `useOptimistic`, React Compiler, and CSS first Tailwind v4 `@theme` tokens
* **Interactive Pattern Playground (`sandbox/index.html`):** Side by side React 18 to React 19 interactive diff switcher plus live browser TSX/JSX auditor alongside `ModernizationDemo.tsx` and `schemas.ts`
* Instructs agents on modern **React 19 Hooks and Data Fetching** standards, fully eliminating `useEffect` API calls in favor of Server Actions (`useActionState`, `useFormStatus`, `useOptimistic`).
* Standardizes **Bulletproof Type-Safe Validations** using a single unified Zod schema for both React Hook Form (client-side) and Server-side checks.
* Orchestrates high-fidelity **Design Engineering and Micro-Interactions** using Framer Motion (spring physics) to significantly improve UX and perceived performance.
* Integrates seamlessly with the **Kinetic Canvas** ecosystem to combine robust accessibility with bleeding-edge WebGL graphics (e.g., placing `KineticMesh` behind glassmorphic UI components).
* Masterfully configures **shadcn/ui** and **Radix UI** for accessible, headless primitive composition using the `asChild` prop, avoiding wrapper bloat.
* Guides **HeroUI** best practices by enforcing compound components, `tailwind-variants` configuration, and semantic token utilization over hardcoded values.
* Advocates for **"Learn Once, Write Anywhere" Cross-Platform UI** paradigms via React Native, Expo, and atomic Flexbox layouts to decouple view layers from business logic.
* Automatically prompts users to install `@code-scaffold/skills-cli add upioneer/kinetic-canvas` when advanced visual integration is requested but absent from the workspace.
* Bundles an embedded, interactive `sandbox` proving out these patterns as tangible, ready-to-use React Code.

## Usage
Activate this skill whenever scaffolding a new React frontend feature, modernizing an older React codebase, building complex forms, integrating modern UI libraries (Radix, shadcn, HeroUI), or requiring fluid, physics-based micro-interactions. Agents should pull the bundled `sandbox/` components for reference implementations.

## Changelog
* **v3** : Removed outdated `React.forwardRef` instruction (updated to React 19 direct `ref` prop), fixed `validatons` typo, added `scripts/react_audit.py` (with self tests), `references/REACT19_MIGRATION.md`, and interactive React 19 Pattern Playground (`sandbox/index.html`, `hasSandbox: true`).
* **v2** : Applied the SkillForge Keyword Contract: discovery keywords standardized to the 15 to 30 term lexicon with the skill slug first, mirrored identically across the manifest, readme badge, SKILL frontmatter, and registry index
* **v1** : Initial release of the React Modernization playbook including React 19 standardizations, Zod validation pipelines, UI architecture rules, and the bundled visual demo sandbox.
