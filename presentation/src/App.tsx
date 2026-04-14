import { Nav } from './components/Nav.tsx'
import { Hero } from './components/Hero.tsx'
import { Objectives } from './components/Objectives.tsx'
import { Formula } from './components/Formula.tsx'
import { CodeFlow } from './components/CodeFlow.tsx'
import { Diagrams } from './components/Diagrams.tsx'
import { Stack } from './components/Stack.tsx'
import { Footer } from './components/Footer.tsx'
import { Divider } from './components/Section.tsx'

export default function App() {
  return (
    <div className="min-h-screen">
      <Nav />
      <main>
        <Hero />
        <Divider />
        <Objectives />
        <Divider />
        <Formula />
        <Divider />
        <CodeFlow />
        <Divider />
        <Diagrams />
        <Divider />
        <Stack />
      </main>
      <Footer />
    </div>
  )
}
