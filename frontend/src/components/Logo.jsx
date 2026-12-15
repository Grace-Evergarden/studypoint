export default function Logo({ large = false }) {
  return (
    <span className="flex items-center gap-2">
      <span className={`grid place-items-center rounded-lg bg-indigo-600 text-white ${large ? "h-10 w-10" : "h-8 w-8"}`}>
        <svg viewBox="0 0 24 24" className={large ? "h-6 w-6" : "h-5 w-5"} fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
          <path d="M4 19.5V5a2 2 0 0 1 2-2h12v16H6a2 2 0 0 0-2 2.5Z" />
          <path d="M8 7h6M8 11h6" strokeLinecap="round" />
        </svg>
      </span>
      <span className={`font-bold tracking-tight text-slate-900 ${large ? "text-2xl" : "text-lg"}`}>StudyPoint</span>
    </span>
  );
}
