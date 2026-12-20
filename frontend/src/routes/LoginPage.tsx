import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import { api, setTokens } from '../lib/apiClient'

export function LoginPage() {
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [cargando, setCargando] = useState(false)

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault()
    setError(null)
    setCargando(true)
    try {
      const { data } = await api.post('/api/auth/login', { email, password })
      setTokens(data)
      navigate('/')
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 401) {
        setError('Credenciales inválidas')
      } else {
        setError('No se pudo conectar con el servidor')
      }
    } finally {
      setCargando(false)
    }
  }

  return (
    <div className="login-shell">
      <div className="login-card">
        <h1>Licitium</h1>
        <p>Inteligencia comercial para licitaciones públicas</p>
        <form onSubmit={onSubmit}>
          <label htmlFor="email">Correo</label>
          <input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          <label htmlFor="password">Contraseña</label>
          <input
            id="password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          <button className="btn-primary" type="submit" disabled={cargando}>
            {cargando ? 'Ingresando...' : 'Ingresar'}
          </button>
          {error && <p className="error-text">{error}</p>}
        </form>
      </div>
    </div>
  )
}
