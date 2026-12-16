import Logo from "./Logo";

// Split-screen layout shared by the login and register pages.
export default function AuthLayout({ title, subtitle, children }) {
  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      <section className="hidden flex-col justify-between bg-gradient-to-br from-indigo-600 to-violet-700 p-12 text-white lg:flex">
        <span className="text-lg font-bold">StudyPoint</span>
        <div>
          <h2 className="text-4xl font-bold leading-tight">Turn lecture slides into a study plan.</h2>
          <ul className="mt-8 space-y-4 text-indigo-100">
            <li className="flex gap-3"><span aria-hidden="true">📄</span> Upload a lecture PDF</li>
            <li className="flex gap-3"><span aria-hidden="true">✨</span> Get an AI summary, flashcards and a quiz</li>
            <li className="flex gap-3"><span aria-hidden="true">🎯</span> Practise and track what you know</li>
          </ul>
        </div>
        <span className="text-sm text-indigo-200">Group 9 · CSCI 3509</span>
      </section>

      <section className="flex items-center justify-center bg-slate-50 px-4 py-12">
        <div className="w-full max-w-sm">
          <div className="mb-8 lg:hidden">
            <Logo large />
          </div>
          <h1 className="text-2xl font-bold text-slate-900">{title}</h1>
          <p className="mt-1 mb-6 text-sm text-slate-500">{subtitle}</p>
          {children}
        </div>
      </section>
    </div>
  );
}
