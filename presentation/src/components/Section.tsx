interface SectionProps {
  id: string
  title: string
  children: React.ReactNode
  className?: string
}

export function Section({ id, title, children, className = '' }: SectionProps) {
  return (
    <section
      id={id}
      className={`mx-auto max-w-6xl px-6 py-16 ${className}`}
    >
      <h2 className="mb-8 text-2xl font-bold text-slate-100 sm:text-3xl">
        {title}
      </h2>
      {children}
    </section>
  )
}

export function Divider() {
  return <div className="mx-auto max-w-6xl border-t border-slate-800 px-6" />
}
