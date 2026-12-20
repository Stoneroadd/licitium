import type { ReactNode } from 'react'
import { Navigate, NavLink, Route, Routes } from 'react-router-dom'
import { getTokens } from './lib/apiClient'
import { LoginPage } from './routes/LoginPage'
import { MissionControlPage } from './routes/MissionControlPage'
import { OportunidadDetailPage } from './routes/OportunidadDetailPage'
import { RadarPage } from './routes/RadarPage'

function RutaProtegida({ children }: { children: ReactNode }) {
  if (!getTokens()) return <Navigate to="/login" replace />
  return <>{children}</>
}

function AppShell({ children }: { children: ReactNode }) {
  return (
    <div className="app-shell">
      <aside className="app-sidebar">
        <div className="brand">Licitium</div>
        <NavLink to="/" end>
          Mission Control
        </NavLink>
        <NavLink to="/radar">Radar nacional</NavLink>
      </aside>
      <main className="app-content">{children}</main>
    </div>
  )
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route
        path="/"
        element={
          <RutaProtegida>
            <AppShell>
              <MissionControlPage />
            </AppShell>
          </RutaProtegida>
        }
      />
      <Route
        path="/radar"
        element={
          <RutaProtegida>
            <AppShell>
              <RadarPage />
            </AppShell>
          </RutaProtegida>
        }
      />
      <Route
        path="/oportunidades/:id"
        element={
          <RutaProtegida>
            <AppShell>
              <OportunidadDetailPage />
            </AppShell>
          </RutaProtegida>
        }
      />
    </Routes>
  )
}
