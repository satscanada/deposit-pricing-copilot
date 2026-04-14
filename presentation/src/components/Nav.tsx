interface NavLink {
  href: string
  label: string
}

const links: NavLink[] = [
  { href: '#objectives', label: 'Objectives' },
  { href: '#formula', label: 'Formula' },
  { href: '#code-flow', label: 'Code Flow' },
  { href: '#diagrams', label: 'Diagrams' },
  { href: '#stack', label: 'Stack' },
]

export function Nav() {
  return (
    <header className="sticky top-0 z-50 border-b border-slate-800 bg-slate-950/90 backdrop-blur">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-3">
        <span className="font-semibold text-blue-400 tracking-tight">
          Deposit Pricing Copilot
        </span>
        <nav className="hidden gap-6 text-sm text-slate-400 sm:flex">
          {links.map(({ href, label }) => (
            <a
              key={href}
              href={href}
              className="hover:text-slate-100 transition-colors"
            >
              {label}
            </a>
          ))}
        </nav>
        <a
          href="https://github.com/sathishkr/deposit-pricing-copilot"
          target="_blank"
          rel="noopener noreferrer"
          className="text-xs text-slate-500 hover:text-slate-300 transition-colors"
        >
          GitHub ↗
        </a>
      </div>
    </header>
  )
}
