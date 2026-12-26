/** Placeholder until M1 task 6 builds the real locked dashboard (spec §5). */
export function LockedDashboard() {
  return (
    <main className="flex min-h-dvh flex-col items-center justify-center gap-6 bg-slate-950 p-8 text-center text-slate-50">
      <svg
        aria-hidden="true"
        viewBox="0 0 24 24"
        className="size-28 text-amber-300"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.5"
        strokeLinecap="round"
        strokeLinejoin="round"
      >
        <rect x="5" y="11" width="14" height="10" rx="2" />
        <path d="M8 11V7a4 4 0 0 1 8 0v4" />
      </svg>
      <h1 className="text-6xl font-semibold">Locked</h1>
      <p className="text-2xl text-slate-300">The dashboard will appear here.</p>
    </main>
  )
}
