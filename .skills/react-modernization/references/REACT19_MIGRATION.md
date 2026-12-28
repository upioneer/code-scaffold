# React 18 to React 19 Migration Reference

Copy-paste before/after upgrades matching the `scripts/react_audit.py` ruleset.

---

## 1. Direct `ref` Prop (Replaces Deprecated `forwardRef`)

```tsx
// Before (React 18)
const Input = React.forwardRef<HTMLInputElement, Props>(({ label, ...rest }, ref) => (
  <input ref={ref} aria-label={label} {...rest} />
));

// After (React 19)
export function Input({ ref, label, ...rest }: Props & { ref?: React.Ref<HTMLInputElement> }) {
  return <input ref={ref} aria-label={label} {...rest} />;
}
```

---

## 2. Context Without `.Provider`

```tsx
// Before
<ThemeContext.Provider value={theme}>{children}</ThemeContext.Provider>

// After (React 19)
<ThemeContext value={theme}>{children}</ThemeContext>
```

---

## 3. Default Props via Destructuring

```tsx
// Removed in React 19
Card.defaultProps = { variant: 'default' };

// After
export function Card({ variant = 'default', children }: CardProps) { ... }
```

---

## 4. Actions, `useActionState`, and `useOptimistic`

```tsx
const [state, formAction, isPending] = useActionState(saveItemAction, initialState);
const [optimisticItems, addOptimistic] = useOptimistic(items, (cur, next) => [...cur, next]);
```

---

## 5. React Compiler & Tailwind v4 Tokens

* Enable **React Compiler** in Vite/Next configs so `useMemo`, `useCallback`, and `React.memo` become automatic optimizations rather than manual boilerplate.
* Use CSS-first **Tailwind v4 `@theme`** blocks with semantic `oklch(...)` tokens instead of legacy JS `tailwind.config.js` color objects.
