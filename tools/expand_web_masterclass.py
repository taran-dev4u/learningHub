import os
import sys
import tempfile
import time
import re
import html as html_lib

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def atomic_write(filepath, content):
    d = os.path.dirname(os.path.abspath(filepath))
    with tempfile.NamedTemporaryFile('w', dir=d, delete=False, encoding='utf-8', newline='\n') as tf:
        tf.write(content)
        temp_name = tf.name
    for attempt in range(4):
        try:
            os.replace(temp_name, filepath)
            break
        except OSError:
            if attempt == 3:
                raise
            time.sleep(0.1 * (attempt + 1))
    if os.path.exists(temp_name):
        try:
            os.unlink(temp_name)
        except OSError:
            pass


# 55 Concepts across 11 Subsections (18.1.1 to 18.11.5)
WEB_SUBSECTIONS = [
    {
        "num": "18.1",
        "title": "Browser Internals, Rendering Pipeline & JavaScript Runtime",
        "desc": "Critical Rendering Path (DOM/CSSOM/Layout/Paint/Composite), V8 hidden classes & GC, event loop macrotasks vs microtasks & rAF, modern ESM/closures/WeakMap, and Web Workers / Service Workers.",
        "concepts": [
            ("18.1.1", "Critical Rendering Path (CRP): DOM, CSSOM, Render Tree, Layout, Paint & Composite",
             "How browsers parse HTML/CSS into Render Trees, why layout thrashing (forced synchronous reflow) kills 60fps jank, and promoting transform/opacity animations to GPU compositor layers.",
             "https://www.youtube.com/watch?v=CHwwSgKfXDE", "00:00", "Udacity", "https://web.dev/articles/critical-rendering-path/render-tree-construction"),
            ("18.1.2", "V8 & JS Engine Internals: Call Stack, Heap, Hidden Classes, Inline Caches & GC",
             "Understanding Ignition bytecode, TurboFan JIT optimization, monomorphic vs megamorphic Inline Caches (Hidden Classes/Shapes), and generational Orinoco garbage collection pauses.",
             "https://www.youtube.com/watch?v=BzQUTNs5RCM", "00:00", "hashseed", "https://v8.dev/blog/fast-properties"),
            ("18.1.3", "Event Loop Mechanics: Macrotasks, Microtask Queue (Promise), rAF & Long Tasks",
             "Exact ordering between call stack drains, Promise/queueMicrotask starvation, requestAnimationFrame paint ticks, and splitting >50ms Long Tasks to preserve responsiveness.",
             "https://www.youtube.com/watch?v=cCOL7MC4Pl0", "00:00", "JSConf", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Event_loop"),
            ("18.1.4", "Modern ECMAScript Foundations: Closures, Prototypes, ESM Modules & WeakMap",
             "Lexical closure scopes and memory retention traps, prototype delegation chains, static ES Module live bindings & top-level await, and GC-friendly WeakMap/WeakRef caches.",
             "https://www.youtube.com/watch?v=47SPG8TvUXA", "00:00", "Web Dev Simplified", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Modules"),
            ("18.1.5", "Web Workers, SharedArrayBuffer, Service Workers & Off-Main-Thread Compute",
             "Offloading heavy parsing/crypto/WASM off the UI thread with Web Workers + Comlink, Atomics over SharedArrayBuffer, and Service Worker network proxy lifecycles.",
             "https://www.youtube.com/watch?v=Iz5f3ctn1W8", "00:00", "Monsterlessons Academy", "https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API/Using_web_workers"),
        ],
    },
    {
        "num": "18.2",
        "title": "Semantic HTML, Accessibility (WCAG) & Modern CSS Layout",
        "desc": "Semantic HTML5 landmarks and native Popover/Dialog top-layer APIs, WCAG 2.2 ARIA & keyboard accessibility, Flexbox/Grid/Subgrid layouts, CSS @layer/@container queries, and Tailwind/CSS Modules design systems.",
        "concepts": [
            ("18.2.1", "Semantic HTML5, Document Landmarks, Forms & Native Popover / Dialog APIs",
             "Structuring accessible main/nav/article landmarks, native constraint validation, and zero-JS top-layer modals/tooltips via <dialog showModal()> and the Popover API.",
             "https://www.youtube.com/watch?v=0_wgyB64a8I", "00:00", "camelCase", "https://developer.mozilla.org/en-US/docs/Web/HTML/Element/dialog"),
            ("18.2.2", "Accessibility Engineering (WCAG 2.2): ARIA Roles, Focus Management & Screen Readers",
             "First rule of ARIA (prefer native HTML), managing roving tabindex and modal focus traps, live regions (aria-live), color contrast ratios (4.5:1), and visible focus indicators.",
             "https://www.youtube.com/watch?v=VyWRmepESoQ", "00:00", "RoadsideCoder", "https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA"),
            ("18.2.3", "Modern CSS Layout Systems: Flexbox, CSS Grid, Subgrid & Intrinsic Sizing",
             "1D Flexbox alignment vs 2D CSS Grid tracks, inheriting parent grid tracks cleanly with Subgrid, and responsive fluid layouts without media-query sprawl via minmax() and clamp().",
             "https://www.youtube.com/watch?v=aEj6k-gi9-s", "00:00", "Coding2GO", "https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout/Subgrid"),
            ("18.2.4", "CSS Cascade Layers (@layer), Specificity, Custom Properties & @container Queries",
             "Controlling third-party stylesheet specificity conflicts deterministically with @layer, dynamic runtime CSS variables, and component-driven @container / :has() responsive styling.",
             "https://www.youtube.com/watch?v=vK8vj1l_oRk", "00:00", "W3C", "https://developer.mozilla.org/en-US/docs/Web/CSS/@layer"),
            ("18.2.5", "Design Systems & Styling Architectures: Tailwind CSS v4, CSS Modules & Tokens",
             "Comparing utility-first CSS (Tailwind CSS v4 @theme tokens), scoped CSS Modules, and zero-runtime CSS-in-JS for multi-brand theming and minimal runtime style recalculation.",
             "https://www.youtube.com/watch?v=60wjnljcoGU", "00:00", "Chris Good", "https://tailwindcss.com/docs/theme"),
        ],
    },
    {
        "num": "18.3",
        "title": "TypeScript Type System & Compiler Engineering",
        "desc": "Structural typing, discriminated unions and satisfies, generics and variance, conditional/infer/mapped type-level programming, strict tsconfig.json flags, and Zod runtime boundary validation.",
        "concepts": [
            ("18.3.1", "Structural Typing, Discriminated Unions, unknown vs any & satisfies",
             "Designing impossible-to-represent-invalid states via tagged union narrowing and exhaustive never checks, replacing unsafe any with unknown, and preserving literal inference via satisfies.",
             "https://www.youtube.com/watch?v=d9dgzEA5Zw4", "00:00", "Steve (Builder.io)", "https://www.typescriptlang.org/docs/handbook/2/narrowing.html"),
            ("18.3.2", "Generics, Variance (in/out), Constraints & Type-Safe Builder Patterns",
             "Writing reusable generic functions and components with extends constraints, explicit variance annotations (in T, out T) for compiler speed, and fluent builder APIs.",
             "https://www.youtube.com/watch?v=EGeMcg2hUq8", "00:00", "Tech Tube", "https://www.typescriptlang.org/docs/handbook/2/generics.html"),
            ("18.3.3", "Type-Level Programming: Conditional Types, infer, Mapped Types & Template Literals",
             "Extracting return/promise/route parameter types dynamically using conditional extends + infer, transforming keys with homomorphic mapped types, and typed route/event string patterns.",
             "https://www.youtube.com/watch?v=IUyEyeEUVO0", "00:00", "code.coffee.repeat", "https://www.typescriptlang.org/docs/handbook/2/conditional-types.html"),
            ("18.3.4", "tsconfig.json Strictness (noUncheckedIndexedAccess) & Declaration Files (.d.ts)",
             "Hardening builds with strict, noUncheckedIndexedAccess, exactOptionalPropertyTypes, isolatedModules/verbatimModuleSyntax for fast bundlers, and authoring clean .d.ts module augmentations.",
             "https://www.youtube.com/watch?v=s_CZeWuEZ_s", "00:00", "Maksim Ivanov", "https://www.typescriptlang.org/tsconfig/"),
            ("18.3.5", "Runtime Boundary Validation: Bridging Static TypeScript with Zod / Valibot",
             "Remembering TypeScript erases types at runtime—parsing untrusted JSON API responses, URL search params, and env vars safely through Zod/Valibot schemas with z.infer<typeof S>.",
             "https://www.youtube.com/watch?v=9DO4RbFH4YI", "00:00", "Interview Browser", "https://zod.dev/"),
        ],
    },
    {
        "num": "18.4",
        "title": "React Core Internals, Fiber & Concurrent Rendering",
        "desc": "Virtual DOM reconciliation and Fiber cooperative scheduling, hooks linked-list internals & stale closures, useEffect discipline, React 19 concurrent transitions/Suspense/useOptimistic, and React Compiler.",
        "concepts": [
            ("18.4.1", "React Virtual DOM, Reconciliation Keys & Fiber Cooperative Scheduling",
             "How React diffs component trees in O(n), why stable key props prevent state corruption and DOM remounts, and how Fiber interruptible work-in-progress trees keep UI input responsive.",
             "https://www.youtube.com/watch?v=6okP_QuX4uM", "00:00", "Power Programmer", "https://react.dev/learn/preserving-and-resetting-state"),
            ("18.4.2", "Hooks Internals & Rules: useState vs useReducer, Stale Closures & Custom Hooks",
             "Why hooks rely on deterministic call order, avoiding stale closure bugs via functional state updates (prev => ...), modeling complex transitions with useReducer, and composable custom hooks.",
             "https://www.youtube.com/watch?v=rgp_iCVS8ys", "00:00", "Cosden Solutions", "https://react.dev/reference/react/hooks"),
            ("18.4.3", "useEffect Discipline: External Synchronization vs Event Handlers & Derived State",
             "Eliminating redundant cascading re-renders by deriving values inline during render, moving user-triggered logic to event handlers, and writing race-condition-free effect cleanups.",
             "https://www.youtube.com/watch?v=MFj_S0Nof90", "00:00", "Web Dev Simplified", "https://react.dev/learn/you-might-not-need-an-effect"),
            ("18.4.4", "Concurrent React 19: useTransition, useDeferredValue, Suspense & useOptimistic",
             "Marking non-urgent filter/route updates as interruptible transitions, orchestrating declarative loading fallbacks with Suspense, and instant UI feedback via useOptimistic.",
             "https://www.youtube.com/watch?v=M3mGY0pgFk0", "00:00", "Web Dev Simplified", "https://react.dev/reference/react/useTransition"),
            ("18.4.5", "Memoization & React Compiler: React.memo, useMemo, useCallback & Auto-Memo",
             "Understanding when referential identity actually matters, why manual useMemo/useCallback clutter fails on unstable props, and how React Compiler auto-memoizes fine-grained JSX.",
             "https://www.youtube.com/watch?v=Yh2eH4fXgbU", "00:00", "Theo - t3.gg", "https://react.dev/learn/react-compiler"),
        ],
    },
    {
        "num": "18.5",
        "title": "State Management, Server Cache & Client Data Fetching",
        "desc": "Separating client UI state from async server cache, TanStack Query SWR/invalidation/optimistic updates, Zustand/Jotai/XState, React Hook Form + Zod, and WebSockets/SSE/IndexedDB sync.",
        "concepts": [
            ("18.5.1", "Client UI State vs Server Cache: Why Context/Redux Struggles with Remote Data",
             "Why Context API broadcasts re-renders to all consumers and manual fetch+Redux boilerplate breaks down on caching, deduplication, stale retries, and window-focus revalidation.",
             "https://www.youtube.com/watch?v=HmilJ-JkSMw", "00:00", "GoAIRm", "https://react.dev/learn/managing-state"),
            ("18.5.2", "TanStack Query (React Query): Stale-While-Revalidate, Invalidation & Optimistic UI",
             "Managing query keys cleanly, staleTime vs gcTime caching lifecycles, request deduplication, infinite scroll pagination, and rollback-safe optimistic mutations.",
             "https://www.youtube.com/watch?v=vd1FibkKI78", "00:00", "MyConceptCraft", "https://tanstack.com/query/latest/docs/framework/react/overview"),
            ("18.5.3", "Scalable Client State: Zustand, Jotai Atomic State & XState Finite State Machines",
             "Selector-subscribed Zustand stores avoiding context re-renders, bottom-up Jotai atoms for high-frequency grids/canvas UIs, and eliminating impossible multi-step states with XState.",
             "https://www.youtube.com/watch?v=Kbq6n-iJffs", "00:00", "FrontendClass", "https://zustand.docs.pmnd.rs/"),
            ("18.5.4", "Complex Forms & Validation: React Hook Form, Uncontrolled Refs & Server Errors",
             "Building 60fps large forms via uncontrolled DOM refs (zero keystroke re-renders), Zod resolver validation, dynamic useFieldArray lists, and mapping 422 backend field errors.",
             "https://www.youtube.com/watch?v=cc_xmawJ8Kg", "00:00", "Cosden Solutions", "https://react-hook-form.com/get-started"),
            ("18.5.5", "Real-Time Client Sync: WebSockets, SSE Streams & IndexedDB Offline-First",
             "Patching TanStack Query caches incrementally from WebSocket/SSE events, buffering LLM token streams smoothly, and persisting local-first mutation queues in IndexedDB.",
             "https://www.youtube.com/watch?v=X_DdIXrmWOo", "00:00", "System Design School", "https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API"),
        ],
    },
    {
        "num": "18.6",
        "title": "Full-Stack React: Next.js, Server Components & Edge Rendering",
        "desc": "CSR/SSR/SSG/ISR/PPR rendering spectrum, React Server Components & Server Actions, streaming SSR with Suspense, Next.js App Router caching & middleware, and end-to-end typed tRPC/OpenAPI.",
        "concepts": [
            ("18.6.1", "Rendering Spectrum: CSR, SSR, SSG, Incremental Static Regeneration (ISR) & PPR",
             "Choosing Client-Side Rendering for internal apps vs SSR/Streaming for dynamic SEO/TTFB vs SSG/ISR/Partial Prerendering combining static shells with dynamic edge holes.",
             "https://www.youtube.com/watch?v=XwswPqIXYoI", "00:00", "basarat", "https://nextjs.org/docs/app/building-your-application/rendering"),
            ("18.6.2", "React Server Components (RSC) & Server Actions: Zero-Bundle Server Execution",
             "Running DB/ORM queries directly inside async Server Components with zero client JS shipped, crossing 'use client' serialization boundaries safely, and progressive Server Actions.",
             "https://www.youtube.com/watch?v=VIwWgV3Lc6s", "00:00", "Theo - t3.gg", "https://react.dev/reference/rsc/server-components"),
            ("18.6.3", "Streaming SSR & Nested Suspense Boundaries: Eliminating Request Waterfalls",
             "Sending the HTML shell immediately while slow data fetches stream out-of-order into Suspense boundaries, and parallelizing data loading via Promise.all / preload patterns.",
             "https://www.youtube.com/watch?v=cwjsoOZVK34", "00:00", "Codevolution", "https://nextjs.org/docs/app/building-your-application/routing/loading-ui-and-streaming"),
            ("18.6.4", "Next.js App Router Internals: Layouts, Route Handlers, Middleware & Caching",
             "Mastering nested persistent layouts, Edge Middleware auth/routing gates, Request Memoization vs Data Cache vs Full Route Cache, and on-demand revalidateTag invalidation.",
             "https://www.youtube.com/watch?v=1afNuqtb7q8", "00:00", "Codevolution", "https://nextjs.org/docs/app/building-your-application/caching"),
            ("18.6.5", "Full-Stack Type Safety: End-to-End Typed Contracts with tRPC & OpenAPI Codegen",
             "Sharing backend router schemas directly with frontend React hooks via tRPC (zero codegen) or generating typed TanStack Query clients from OpenAPI / GraphQL codegen.",
             "https://www.youtube.com/watch?v=qBXrwFsFK1Q", "00:00", "Prisma", "https://trpc.io/docs"),
        ],
    },
    {
        "num": "18.7",
        "title": "Build Tooling, Bundlers & Monorepo Architecture",
        "desc": "ESM vs CJS, Vite/esbuild/Rollup/Rolldown tree shaking & HMR, dynamic import() code splitting, pnpm workspaces + Turborepo/Nx monorepos, Module Federation trade-offs, and Biome/Oxlint/Knip.",
        "concepts": [
            ("18.7.1", "Module Formats & Bundlers: ESM vs CJS, Tree Shaking, esbuild, Rollup & Vite HMR",
             "Why CommonJS blocks static tree shaking, how Vite serves native ESM with esbuild pre-bundling for instant HMR, and Rollup/Rolldown production bundle optimization.",
             "https://www.youtube.com/watch?v=9c4HLqk1ExA", "00:00", "Alexander Lichter", "https://vite.dev/guide/why.html"),
            ("18.7.2", "Code Splitting & Chunking: Dynamic import(), Route Lazy Loading & Vendor Caching",
             "Shrinking initial JS payloads via React.lazy + dynamic import(), separating stable vendor chunks from volatile app code, and inspecting bloat via bundle visualizers.",
             "https://www.youtube.com/watch?v=trYfDFel8e8", "00:00", "Web Tech Talk", "https://vite.dev/guide/features.html#async-chunk-loading-optimization"),
            ("18.7.3", "Frontend Monorepos: pnpm Workspaces, Turborepo / Nx Remote Caching & Shared UI",
             "Managing apps + shared UI/config packages cleanly with pnpm content-addressable store, workspace:* links, and Turborepo/Nx content-hashed remote build caching.",
             "https://www.youtube.com/watch?v=9iU_IE6vnJ8", "00:00", "Fireship", "https://turborepo.com/docs"),
            ("18.7.4", "Micro-Frontends & Composition: Module Federation vs Monolith Trade-Offs",
             "Sharing runtime dependencies and independent team deployments with Webpack/Rspack Module Federation—and when simpler monorepo packages or reverse-proxy routing beat micro-frontends.",
             "https://www.youtube.com/watch?v=vKIfA3ToPSE", "00:00", "Hands On Course Demo", "https://webpack.js.org/concepts/module-federation/"),
            ("18.7.5", "Code Quality & Automation: ESLint Flat Config, Biome/Oxlint, Prettier & Knip",
             "Replacing sluggish JS linters with Rust-powered Biome/Oxlint, enforcing React Hook & A11y lint rules, and deleting unused files/exports/dependencies automatically with Knip.",
             "https://www.youtube.com/watch?v=x5kwmIaPty8", "00:00", "Web Dev Simplified", "https://biomejs.dev/guides/getting-started/"),
        ],
    },
    {
        "num": "18.8",
        "title": "Web Performance & Core Web Vitals Engineering",
        "desc": "Optimizing LCP, INP, and CLS Core Web Vitals, preload/fetchpriority/AVIF/font strategies, TanStack Virtual & main-thread yielding, Workbox HTTP/SW caching, and Chrome DevTools Performance flamegraphs.",
        "concepts": [
            ("18.8.1", "Core Web Vitals: LCP (Largest Contentful Paint), INP & CLS Optimization",
             "Diagnosing the three real-user field vitals: cutting hero LCP (<2.5s), eliminating main-thread event-handler lag for INP (<200ms), and reserving explicit aspect-ratios for CLS (<0.1).",
             "https://www.youtube.com/watch?v=H4Lw3TmwYSE", "00:00", "MetricVault", "https://web.dev/articles/vitals"),
            ("18.8.2", "Network & Asset Optimization: Preload, Preconnect, fetchpriority, AVIF & Fonts",
             "Breaking network discovery chains with link rel=preconnect and fetchpriority='high' on hero images, responsive srcset AVIF/WebP delivery, and size-adjusted font-display: swap.",
             "https://www.youtube.com/watch?v=sF2P84kgXog", "00:00", "Elementive", "https://web.dev/articles/fetch-priority"),
            ("18.8.3", "Main-Thread & List Optimization: TanStack Virtual, Debouncing & scheduler.yield()",
             "Rendering 100,000-row tables at 60fps by mounting only visible viewport windows via TanStack Virtual, and yielding heavy client work back to browser input with scheduler.yield().",
             "https://www.youtube.com/watch?v=DBdo7mmuGx4", "00:00", "Austin Davis", "https://web.dev/articles/optimize-long-tasks"),
            ("18.8.4", "HTTP/Browser Caching, Compression & Service Worker Workbox Strategies",
             "Combining Cache-Control: public, max-age=31536000, immutable on hashed assets with no-cache HTML entrypoints, and Workbox StaleWhileRevalidate / NetworkFirst caching.",
             "https://www.youtube.com/watch?v=cTUIsvTDGHs", "00:00", "Microsoft Developer", "https://developer.chrome.com/docs/workbox"),
            ("18.8.5", "Performance Profiling: Chrome DevTools Flamegraphs, Lighthouse CI & Heap Snapshots",
             "Capturing CPU throttling traces in DevTools Performance panel, spotting React commit bottlenecks and detached DOM node memory leaks, and enforcing bundle/CWV budgets in Lighthouse CI.",
             "https://www.youtube.com/watch?v=BHqxD9qr6Gw", "00:00", "Chrome for Developers", "https://developer.chrome.com/docs/devtools/performance"),
        ],
    },
    {
        "num": "18.9",
        "title": "Web Security, Browser Isolation & Identity Flows",
        "desc": "XSS neutralization and strict nonce CSP/Trusted Types, HttpOnly cookies vs localStorage + CSRF/BFF auth, CORS preflight/SRI/clickjacking, npm provenance & prototype pollution, and Partytown third-party isolation.",
        "concepts": [
            ("18.9.1", "XSS Prevention & Content Security Policy (CSP): Nonces, strict-dynamic & Trusted Types",
             "Blocking stored/DOM XSS beyond React's JSX escaping (dangerouslySetInnerHTML, javascript: hrefs) via cryptographic per-request CSP nonces, strict-dynamic, and DOMPurify + Trusted Types.",
             "https://www.youtube.com/watch?v=txHc4zk6w3s", "00:00", "Jan Goebel", "https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP"),
            ("18.9.2", "Browser Authentication: HttpOnly/SameSite Cookies vs localStorage, CSRF & BFF",
             "Why storing JWTs in localStorage exposes tokens to any XSS script/dependency, securing sessions with HttpOnly + Secure + SameSite=Lax cookies, CSRF tokens, and BFF proxies.",
             "https://www.youtube.com/watch?v=NuVYDs16S2I", "00:00", "NodeZero CS & Systems", "https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html"),
            ("18.9.3", "CORS Preflight Caching, Subresource Integrity (SRI) & Clickjacking Defense",
             "Minimizing preflight OPTIONS latency via Access-Control-Max-Age, hashing third-party CDN scripts with integrity='sha384-...', and blocking iframe clickjacking via CSP frame-ancestors.",
             "https://www.youtube.com/watch?v=9_S2MsfQJQI", "00:00", "kinomi_dev_log_EN", "https://developer.mozilla.org/en-US/docs/Web/Security/Subresource_Integrity"),
            ("18.9.4", "Supply-Chain Defense: npm Provenance, Lockfiles, Dependabot & Prototype Pollution",
             "Preventing malicious postinstall scripts (--ignore-scripts), verifying npm provenance attestations, enforcing frozen lockfiles in CI, and guarding against __proto__ pollution.",
             "https://www.youtube.com/watch?v=Rnb0jmy4PuI", "00:00", "Jonathan DeLaigle", "https://docs.npmjs.com/generating-provenance-statements"),
            ("18.9.5", "Privacy & Third-Party Isolation: Partytown Web Workers, PII Masking & Consent",
             "Quarantining heavy analytics/marketing scripts inside Web Workers via Partytown or sandboxed iframes so third-party tags cannot stall INP or scrape sensitive DOM inputs.",
             "https://www.youtube.com/watch?v=zqOnySYnGrQ", "00:00", "This Dot Media", "https://partytown.qwik.dev/"),
        ],
    },
    {
        "num": "18.10",
        "title": "Frontend Testing Pyramid, Visual Regression & Observability",
        "desc": "Vitest + React Testing Library behavior-driven tests, Mock Service Worker (MSW) interception, Playwright auto-waiting & Trace Viewer, Storybook visual & Axe A11y gates, and Sentry/RUM observability.",
        "concepts": [
            ("18.10.1", "Unit & Component Testing: Vitest, React Testing Library & Accessible Queries",
             "Testing user-visible behavior via getByRole/userEvent instead of brittle internal state snapshots, running blazing-fast Vitest suites with jsdom/happy-dom or Browser Mode.",
             "https://www.youtube.com/watch?v=CxSL0knFxAs", "00:00", "PedroTech", "https://vitest.dev/guide/"),
            ("18.10.2", "Deterministic Network Mocking: Mock Service Worker (MSW) Across Tests & Storybook",
             "Intercepting real fetch/Axios/TanStack Query requests at the network layer once with MSW handlers reused seamlessly across Vitest, Storybook stories, and local dev.",
             "https://www.youtube.com/watch?v=e8lbbqSa4e4", "00:00", "Mock Service Worker", "https://mswjs.io/docs/"),
            ("18.10.3", "End-to-End Testing: Playwright Auto-Waiting, Trace Viewer & Parallel CI Sharding",
             "Eliminating flaky sleep() E2E tests via Playwright actionability auto-waiting, network route fixtures, multi-shard CI execution, and time-travel Trace Viewer debugging.",
             "https://www.youtube.com/watch?v=4haDDgia9oA", "00:00", "CodeWave Insights", "https://playwright.dev/docs/intro"),
            ("18.10.4", "Visual Regression & Component Docs: Storybook, Chromatic & Axe A11y Gates",
             "Documenting isolated design-system states in Storybook, catching 1px CSS regressions via visual snapshot diffs, and failing PRs automatically on axe-core WCAG violations.",
             "https://www.youtube.com/watch?v=63nQ9qC3Tck", "00:00", "newline", "https://storybook.js.org/docs/writing-tests"),
            ("18.10.5", "Frontend Observability: Sentry Source Maps, Error Boundaries & RUM Telemetry",
             "Uploading private source maps during CI for readable stack traces, capturing React ErrorBoundary crashes, tracking real-user web-vitals RUM, and scrubbing PII in session replays.",
             "https://www.youtube.com/watch?v=JwPJ8M6NimQ", "00:00", "Datadog", "https://docs.sentry.io/platforms/javascript/guides/react/"),
        ],
    },
    {
        "num": "18.11",
        "title": "Production Web Architecture, Edge Deployment & Triage Runbooks",
        "desc": "i18n/RTL & native Intl formatting, Edge/CDN asset fingerprinting & skew protection, progressive enhancement & feature flags, hydration mismatch & stale-chunk runbooks, and Staff Frontend checklist.",
        "concepts": [
            ("18.11.1", "Internationalization (i18n/l10n), Logical CSS RTL Layouts & Native Intl APIs",
             "Using native browser Intl.DateTimeFormat/NumberFormat/PluralRules (zero moment.js bloat), CSS logical properties (margin-inline-start) for instant RTL, and lazy-loaded locale bundles.",
             "https://www.youtube.com/watch?v=FsoBnIs7kxE", "00:00", "Programming with Umair", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl"),
            ("18.11.2", "Edge & CDN Deployment: Cloudflare Workers/Vercel, Asset Hashing & Skew Protection",
             "Serving fingerprinted immutable static assets globally, running dynamic SSR/auth at the edge, and preventing version-skew ChunkLoadErrors during rolling deploys.",
             "https://www.youtube.com/watch?v=Ja_ycZsYH0o", "00:00", "Cloudflare Developers", "https://developers.cloudflare.com/workers/"),
            ("18.11.3", "Progressive Enhancement, Feature Flags & Graceful Error Recovery (ErrorBoundary)",
             "Wrapping isolated widget subtrees in react-error-boundary with retry resets so one broken chart never white-screens the whole app, plus zero-flicker edge feature flags.",
             "https://www.youtube.com/watch?v=_FuDMEgIy7I", "00:00", "Web Dev Simplified", "https://react.dev/reference/react/Component#catching-rendering-errors-with-an-error-boundary"),
            ("18.11.4", "Hydration Mismatch, Infinite Re-Render Loop & Stale-Chunk Incident Runbooks",
             "Diagnosing SSR/CSR DOM mismatches (Date.now(), browser extensions, invalid HTML nesting), catching useEffect dependency loops, and auto-reloading stale lazy chunks gracefully.",
             "https://www.youtube.com/watch?v=p86L9Z-rLPQ", "00:00", "Akilesh Rao", "https://react.dev/reference/react-dom/client/hydrateRoot"),
            ("18.11.5", "Staff Frontend Architecture Review Checklist: Bundle, A11y, CWV & Security Sign-Off",
             "End-to-end production sign-off: strict TS + Zod boundaries, <170KB gzipped initial JS budget, WCAG 2.2 keyboard/contrast pass, LCP/INP/CLS targets, CSP/HttpOnly auth, and Playwright CI.",
             "https://www.youtube.com/watch?v=OWq74_L5vn0", "00:00", "theSeniorDev", "https://web.dev/learn/performance"),
        ],
    },
]

WEB_RESOURCES_HTML = '''  <div class="resources-section">
    <div class="head" onclick="this.parentElement.classList.toggle('open')">
      <h4>📚 Learn this domain</h4>
      <div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
    </div>
    <div class="resources-body">
      <div class="res-grid">
        <a class="res-link" href="https://react.dev/learn" target="_blank" rel="noopener"><span class="res-icon">⚛️</span><span class="res-title">React Official Documentation &amp; Learn</span><span class="res-source">React</span></a>
        <a class="res-link" href="https://www.typescriptlang.org/docs/" target="_blank" rel="noopener"><span class="res-icon">🔷</span><span class="res-title">TypeScript Handbook &amp; Compiler Reference</span><span class="res-source">TypeScript</span></a>
        <a class="res-link" href="https://developer.mozilla.org/en-US/docs/Web" target="_blank" rel="noopener"><span class="res-icon">🌐</span><span class="res-title">MDN Web Docs (HTML, CSS, JS, Web APIs)</span><span class="res-source">MDN</span></a>
        <a class="res-link" href="https://web.dev/learn/performance" target="_blank" rel="noopener"><span class="res-icon">⚡</span><span class="res-title">web.dev Core Web Vitals &amp; Performance</span><span class="res-source">Google Chrome</span></a>
        <a class="res-link" href="https://nextjs.org/docs" target="_blank" rel="noopener"><span class="res-icon">▲</span><span class="res-title">Next.js App Router &amp; Server Components</span><span class="res-source">Vercel</span></a>
        <a class="res-link" href="https://playwright.dev/docs/intro" target="_blank" rel="noopener"><span class="res-icon">🎭</span><span class="res-title">Playwright End-to-End Testing Docs</span><span class="res-source">Microsoft</span></a>
      </div>
    </div>
  </div>'''

SISTER_GUIDES_HTML = '''  <div class="sister-guides-card">
    <div class="sister-title">🚀 Complete Engineering &amp; Cloud Masterclasses</div>
    <div class="sister-grid">
      <a class="sister-link" href="tech_aws.html">☁️ AWS Cloud</a>
      <a class="sister-link" href="tech_azure.html">🔷 Microsoft Azure</a>
      <a class="sister-link" href="tech_gcp.html">🌐 Google Cloud Platform</a>
      <a class="sister-link" href="tech_linux.html">🐧 Linux &amp; CLI</a>
      <a class="sister-link" href="tech_git.html">🌿 Git &amp; GitHub</a>
      <a class="sister-link" href="tech_docker_k8s.html">🐳 Docker &amp; Kubernetes</a>
      <a class="sister-link" href="tech_cicd.html">🚀 CI/CD Pipelines</a>
      <a class="sister-link" href="tech_terraform.html">🏗️ Terraform IaC</a>
      <a class="sister-link" href="tech_kafka.html">⚡ Apache Kafka</a>
      <a class="sister-link" href="tech_spark.html">📊 Apache Spark</a>
      <a class="sister-link" href="tech_postgres.html">🐘 PostgreSQL</a>
      <a class="sister-link" href="tech_redis.html">🔴 Redis Caching</a>
      <a class="sister-link" href="tech_java.html">☕ Java &amp; Spring Boot</a>
      <a class="sister-link" href="tech_fastapi.html">🐍 Python &amp; FastAPI</a>
      <a class="sister-link" href="tech_apis.html">🔌 Production APIs</a>
      <a class="sister-link" href="tech_observability.html">🔭 Observability &amp; SRE</a>
      <a class="sister-link" href="tech_web.html">⚛️ TypeScript &amp; React</a>
      <a class="sister-link active-hub" href="cloud_aws_azure.html">☁️ Cloud Platforms Hub &rarr;</a>
      <a class="sister-link active-hub" href="all_tech.html">🌐 All-in-One Tech Portal &rarr;</a>
    </div>
  </div>'''

SISTER_PAGES = [
    "tech_aws.html",
    "tech_azure.html",
    "tech_gcp.html",
    "tech_linux.html",
    "tech_git.html",
    "tech_docker_k8s.html",
    "tech_cicd.html",
    "tech_terraform.html",
    "tech_kafka.html",
    "tech_spark.html",
    "tech_postgres.html",
    "tech_redis.html",
    "tech_java.html",
    "tech_fastapi.html",
    "tech_apis.html",
    "tech_observability.html",
    "tech_web.html",
]


def render_subsections_html(subsections):
    out = []
    for sub in subsections:
        num = sub["num"]
        title = sub["title"]
        desc = sub["desc"]
        concepts = sub["concepts"]

        out.append('  <div class="subsection">')
        out.append('    <div class="subsection-head">')
        out.append(f'      <span class="subsection-tag">{num}</span>')
        out.append(f'      <h3>{html_lib.escape(title)}</h3>')
        out.append(f'      <span style="font-size:11px;color:var(--text-faint);">{len(concepts)} concepts</span>')
        out.append('    </div>')
        out.append(f'    <div class="subsection-desc">{html_lib.escape(desc)}</div>')
        out.append('    <ol class="concepts">')

        for cid, cname, cdesc, yurl, ytime, ychan, docurl in concepts:
            norm_name = re.sub(r'[^a-z0-9]+', ' ', cname.lower()).strip()
            start_s = "0"
            m = re.search(r'[?&]t=(\d+)s?', yurl)
            if m:
                start_s = m.group(1)

            out.append(f'      <li data-cid="{cid}" data-name="{html_lib.escape(norm_name)}">')
            out.append('        <div class="done-check" title="Mark as done"></div>')
            out.append('        <div class="bookmark-star" title="Bookmark">☆</div>')
            out.append('        <div>')
            out.append(f'          <div class="cname">{html_lib.escape(cname)}</div>')
            out.append(f'          <div style="font-size:11.5px;color:var(--text-faint);margin-top:2px">{html_lib.escape(cdesc)}</div>')
            out.append('        </div>')
            out.append(
                f'        <div class="res-links">'
                f'<a class="video" href="{html_lib.escape(yurl)}" data-vtitle="{html_lib.escape(cname)}" '
                f'data-vchannel="{html_lib.escape(ychan)}" data-start="{start_s}" data-vdur="" '
                f'target="_blank" rel="noopener" title="Watch walkthrough: {html_lib.escape(cname)}">🎬YT</a>'
                f'<a href="{html_lib.escape(docurl)}" target="_blank" rel="noopener" title="Official Documentation">🌐Doc</a>'
                f'</div>'
            )
            out.append('      </li>')

        out.append('    </ol>')
        out.append('  </div>')
    return '\n'.join(out)


def build_section_18(standalone=False):
    subs_html = render_subsections_html(WEB_SUBSECTIONS)
    focus_right = ""
    if not standalone:
        focus_right = '''<div class="focus-bar-right">
<button class="focus-btn" onclick="navigateDomain(-1)" type="button">← Prev Domain</button>
<button class="focus-btn view-all-btn" onclick="switchDomain('all')" type="button">🌐 View All (18)</button>
<button class="focus-btn" onclick="navigateDomain(1)" type="button">Next Domain →</button>
<a class="focus-btn masterclass-btn" href="tech_web.html">Dedicated Masterclass ↗</a>
</div>
'''
    return f'''<section class="section domain-section" data-domain="web" id="section-18" style="--section-color:hsl(202, 85%, 48%)">
<div id="web"></div>
<div class="domain-focus-bar">
<div class="focus-bar-left">
<span class="focus-bar-pill">Domain 18 of 18</span>
<span class="focus-bar-title">TypeScript, React &amp; Modern Web Architecture</span>
<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>
</div>
{focus_right}</div>
<div class="section-banner" style="background:linear-gradient(135deg, hsl(202, 88%, 42%), hsl(225, 78%, 36%))">
<div class="num">18</div>
<div class="info">
<div class="label">Section 18 of 18</div>
<h2>18. TypeScript, React &amp; Modern Web Architecture</h2>
<div class="meta">11 subsections · 55 concepts</div>
</div>
<div class="ppg">
<div class="pct-text" data-pp-text="18">0 / 55</div>
<div class="pp-track"><div class="pp-fill" data-pp-fill="18"></div></div>
</div>
</div>
<div class="section-desc">
    <div class="tagline">End-to-end TypeScript, React &amp; Modern Web Architecture: Browser CRP/V8/Event Loop/Web Workers, Semantic HTML5/WCAG 2.2 ARIA/CSS Grid-Subgrid-@layer-@container/Tailwind, TypeScript narrowing/generics/conditional types/tsconfig/Zod, React Fiber/Hooks/useEffect/Concurrent 19/Compiler, TanStack Query/Zustand/XState/React Hook Form/IndexedDB, Next.js SSR-ISR-PPR/RSC/Streaming Suspense/tRPC, Vite/Rolldown/Code Splitting/Turborepo/Module Federation/Biome, Core Web Vitals (LCP/INP/CLS)/TanStack Virtual/Workbox/DevTools, CSP/HttpOnly+CSRF/CORS+SRI/npm provenance/Partytown, Vitest/MSW/Playwright/Storybook/Sentry RUM, and i18n/Edge Workers/Hydration &amp; Stale-Chunk runbooks.</div>
    <div class="row"><b>Core Focus:</b> V8 &amp; rendering-path fluency, strict TypeScript + Zod runtime boundaries, React Fiber &amp; TanStack Query server caching, Next.js RSC streaming, Core Web Vitals (LCP/INP/CLS), CSP/HttpOnly web security, and Playwright/MSW testing.</div>
    <div class="row"><b>Production Trade-offs:</b> CSR simplicity vs SSR/RSC streaming TTFB, TanStack Query server cache vs client Zustand/Jotai state, Monorepo Turborepo packages vs Module Federation micro-frontends, and runtime CSS-in-JS vs zero-runtime Tailwind/CSS Modules.</div>
  </div>
{WEB_RESOURCES_HTML}
{subs_html}
</section>'''


def wire_standalone_progress_and_theme(html):
    if "querySelector('[data-pp-text]')" not in html:
        html = re.sub(
            r"(const bar = document\.getElementById\('overall-bar'\);\s*const txt = document\.getElementById\('overall-pct'\);\s*if \(bar\) bar\.style\.width = pct \+ '%';\s*if \(txt\) txt\.textContent = d \+ ' / ' \+ all\.length;)",
            r"""\1
    document.querySelectorAll('.section.domain-section').forEach(sec => {
      const items = sec.querySelectorAll('.concepts li[data-cid]');
      if (!items.length) return;
      let sDone = 0;
      items.forEach(li => { if (doneSet.has(li.dataset.cid)) sDone++; });
      const sPct = Math.round((sDone / items.length) * 100);
      const pTxt = sec.querySelector('[data-pp-text]');
      if (pTxt) pTxt.textContent = sDone + ' / ' + items.length;
      const pFill = sec.querySelector('[data-pp-fill]');
      if (pFill) pFill.style.width = sPct + '%';
    });""",
            html,
            count=1
        )
    html = re.sub(
        r"  const themeBtn = document\.getElementById\('theme-toggle'\);\s*\r?\n\s*if \(themeBtn\) themeBtn\.addEventListener\('click', \(\) => \{[\s\S]*?\}\);",
        '''  const themeBtn = document.getElementById('theme-toggle');
  if (themeBtn) themeBtn.addEventListener('click', () => {
    const navBtn = document.querySelector('[data-hub-theme]');
    if (navBtn) { navBtn.click(); return; }
    let cur = localStorage.getItem(KEY_THEME) || 'dark';
    let next = cur === 'light' ? 'dark' : (cur === 'dark' ? 'black' : 'light');
    localStorage.setItem(KEY_THEME, next);
    localStorage.setItem('hub_theme', next);
    applyTheme(next);
  });''',
        html,
        count=1
    )
    return html


def build_tech_web():
    p = os.path.join(ROOT, 'tech_web.html')
    if os.path.exists(p):
        with open(p, 'r', encoding='utf-8') as f:
            html = f.read()
    else:
        with open(os.path.join(ROOT, 'tech_observability.html'), 'r', encoding='utf-8') as f:
            html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)

    html = re.sub(
        r'<title>[^<]+</title>',
        '<title>TypeScript, React &amp; Modern Web Architecture Masterclass | Taran\'s Learning Hub</title>',
        html,
        count=1
    )
    html = re.sub(
        r'<span class="tech-bc-curr">[^<]+</span>',
        '<span class="tech-bc-curr">TypeScript, React &amp; Modern Web Architecture Masterclass</span>',
        html,
        count=1
    )
    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Frontend &amp; Full-Stack Web &middot; Masterclass 15 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<h1>[^<]+</h1>',
        '<h1>TypeScript, React &amp; Modern Web Architecture Masterclass</h1>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Full-stack web &amp; frontend systems engineering: Browser CRP/V8/Event Loop/Web Workers, Semantic HTML5/WCAG 2.2/Grid-Subgrid/@layer/Tailwind, TypeScript generics/infer/Zod, React Fiber/Hooks/Concurrent 19/Compiler, TanStack Query/Zustand/XState/RHF, Next.js RSC/Streaming SSR/tRPC, Vite/Code Splitting/Turborepo/Biome, Core Web Vitals (LCP/INP/CLS)/TanStack Virtual/Workbox, CSP/HttpOnly/CORS/npm supply-chain, Vitest/MSW/Playwright/Storybook/Sentry, and i18n/Edge/Hydration runbooks.</p>',
        html,
        count=1
    )
    html = re.sub(
        r'<div class="stats">[\s\S]*?</div>\s*(?=<div class="overall-progress">)',
        '''<div class="stats">
    <div class="stat"><div class="n">11</div><div class="l">Subsections</div></div>
    <div class="stat"><div class="n">55</div><div class="l">Concepts</div></div>
    <div class="stat"><div class="n">100%</div><div class="l">Curated</div></div>
    <div class="stat"><div class="n">60+</div><div class="l">Verified Docs &amp; Labs</div></div>
  </div>\n\n  ''',
        html,
        count=1
    )
    html = re.sub(
        r'<span class="pct" id="overall-pct">[^<]+</span>',
        '<span class="pct" id="overall-pct">0 / 55</span>',
        html,
        count=1
    )
    html = re.sub(
        r'placeholder="Search \d+ concepts…"',
        'placeholder="Search 55 concepts…"',
        html,
        count=1
    )

    sec_match = re.search(r'<section class="section domain-section"[^>]*id="section-(?:17|18)"[\s\S]*?</section>', html)
    if not sec_match:
        raise ValueError("Could not find target section in tech_web.html shell")
    html = html[:sec_match.start()] + build_section_18(standalone=True) + html[sec_match.end():]

    html = re.sub(
        r'<div class="sister-guides-card">[\s\S]*?</div>\s*</div>\s*(?=</div>\s*<script>)',
        SISTER_GUIDES_HTML + '\n',
        html,
        count=1
    )
    html = wire_standalone_progress_and_theme(html)

    atomic_write(p, html)
    print("Saved tech_web.html successfully (11 subsections, 55 concepts)!")


def sync_sister_cards():
    for fname in SISTER_PAGES:
        p = os.path.join(ROOT, fname)
        if not os.path.exists(p):
            continue
        with open(p, 'r', encoding='utf-8') as f:
            html = f.read()
        new_html = re.sub(
            r'<div class="sister-guides-card">[\s\S]*?</div>\s*</div>\s*(?=</div>\s*<script>)',
            SISTER_GUIDES_HTML + '\n',
            html,
            count=1
        )
        if new_html != html:
            atomic_write(p, new_html)
            print(f"Synced sister-guides-card in {fname}")


def update_all_tech():
    p = os.path.join(ROOT, 'all_tech.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update domain card indices (/ 14 -> / 15) and add/update #card-web
    html = re.sub(r'(<span class="domain-card-idx">Domain \d+ / )\d+(</span>)', r'\g<1>15\g<2>', html)

    web_card = '''<div class="domain-card" data-domain="web" id="card-web" onclick="switchDomain('web')">
<div class="domain-card-head">
<div class="domain-card-icon">⚛️</div>
<div class="domain-card-meta">
<span class="domain-card-idx">Domain 15 / 15</span>
<h3 class="domain-card-title">TypeScript, React &amp; Modern Web</h3>
</div>
</div>
<p class="domain-card-desc">Browser CRP/V8/Event Loop, WCAG/Grid/@layer, TypeScript generics &amp; Zod, React 19 Fiber/Compiler, TanStack Query/Zustand, Next.js RSC/Streaming/tRPC, Vite/Turborepo, Core Web Vitals, CSP/HttpOnly/CORS, Vitest/MSW/Playwright &amp; Edge runbooks.</p>
<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">TypeScript, React 19, Next.js, CWV &amp; Playwright</span>
</div>
<div class="domain-card-actions">
<button class="domain-btn-view" onclick="event.stopPropagation(); switchDomain('web')" type="button">Focus Domain</button>
<a class="domain-btn-masterclass" href="tech_web.html">Dedicated Masterclass ↗</a>
</div>
</div>'''

    if 'id="card-web"' in html:
        html = re.sub(
            r'<div class="domain-card[^"]*"[^>]*id="card-web"[\s\S]*?(?=<div class="domain-crosslink-card")',
            web_card,
            html,
            count=1
        )
    else:
        html = html.replace('<div class="domain-crosslink-card">', web_card + '<div class="domain-crosslink-card">', 1)

    # 2. Update sticky pill bar (All Tech (15) + TypeScript & React pill)
    html = re.sub(r'All Tech \(\d+\)', 'All Tech (15)', html)
    web_pill = '<button class="d-nav-pill" data-target="web" onclick="switchDomain(\'web\')">⚛️ Web &amp; React</button>'
    if 'data-target="web"' not in html:
        html = html.replace(
            '<a href="cloud_aws_azure.html" class="d-nav-pill link-pill">',
            web_pill + '<a href="cloud_aws_azure.html" class="d-nav-pill link-pill">',
            1
        )

    # 3. Update global section counters (17 -> 18) across all sections
    html = re.sub(r'(<span class="focus-bar-pill">Domain \d+ of )\d+(</span>)', r'\g<1>18\g<2>', html)
    html = re.sub(r'(🌐 View All \()\d+(\))', r'\g<1>18\g<2>', html)
    html = re.sub(r'(<div class="label">Section \d+ of )\d+(</div>)', r'\g<1>18\g<2>', html)

    # 4. Insert or replace section-18
    sec18_html = build_section_18(standalone=False)
    if 'id="section-18"' in html:
        html = re.sub(
            r'<section class="section domain-section"[^>]*id="section-18"[\s\S]*?</section>',
            sec18_html,
            html,
            count=1
        )
    else:
        sec17_end = html.find('</section>', html.find('id="section-17"'))
        if sec17_end == -1:
            raise ValueError("Could not find end of section-17 in all_tech.html")
        insert_pos = sec17_end + len('</section>')
        html = html[:insert_pos] + sec18_html + html[insert_pos:]

    # 5. Update DOMAIN_SLUGS JS array
    if '"web"' not in html:
        html = html.replace(
            '"observability"]',
            '"observability", "web"]',
            1
        )

    # 6. Re-derive actual subsection, concept, and discipline totals across all_tech.html
    total_disciplines = len(re.findall(r'<div class="domain-card"[^>]*data-domain="', html))
    total_subs = len(re.findall(r'<div class="subsection">', html))
    total_concepts = len(re.findall(r'<li[^>]*\bdata-cid="', html))
    print(f"Computed all_tech.html totals: {total_disciplines} disciplines, {total_subs} subsections, {total_concepts} concepts")

    html = re.sub(
        r'<div class="edition">v4 (?:·|&bull;) All-in-One Tech &amp; Engineering Portal (?:·|&bull;) \d+ Disciplines (?:·|&bull;) \d+ Subsections (?:·|&bull;) \d+ Concepts</div>',
        f'<div class="edition">v4 · All-in-One Tech &amp; Engineering Portal · {total_disciplines} Disciplines · {total_subs} Subsections · {total_concepts} Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'(<div class="stat"><div class="n">)\d+(</div><div class="l">Disciplines</div></div>)',
        rf'\g<1>{total_disciplines}\g<2>',
        html
    )
    html = re.sub(
        r'(<div class="stat"><div class="n">)\d+(</div><div class="l">Masterclasses</div></div>)',
        rf'\g<1>{total_disciplines}\g<2>',
        html
    )
    html = re.sub(
        r'(<div class="stat"><div class="n">)\d+(</div><div class="l">Subsections</div></div>)',
        rf'\g<1>{total_subs}\g<2>',
        html
    )
    html = re.sub(
        r'(<div class="stat"><div class="n">)\d+(</div><div class="l">Concepts</div></div>)',
        rf'\g<1>{total_concepts}\g<2>',
        html
    )
    html = re.sub(
        r'<span class="pct" id="overall-pct">[^<]+</span>',
        f'<span class="pct" id="overall-pct">0 / {total_concepts}</span>',
        html
    )
    html = re.sub(
        r'placeholder="Search \d+ engineering &amp; infrastructure concepts…"',
        f'placeholder="Search {total_concepts} engineering &amp; infrastructure concepts…"',
        html
    )

    atomic_write(p, html)
    print("Saved all_tech.html successfully!")


if __name__ == '__main__':
    build_tech_web()
    sync_sister_cards()
    update_all_tech()
    print("Finished building TypeScript, React & Modern Web Architecture Masterclass!")
