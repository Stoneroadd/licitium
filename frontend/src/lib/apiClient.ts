import axios, { type AxiosError, type InternalAxiosRequestConfig } from 'axios'

const BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

const TOKENS_KEY = 'licitium.tokens'

interface Tokens {
  access_token: string
  refresh_token: string
}

export function getTokens(): Tokens | null {
  const raw = localStorage.getItem(TOKENS_KEY)
  return raw ? (JSON.parse(raw) as Tokens) : null
}

export function setTokens(tokens: Tokens) {
  localStorage.setItem(TOKENS_KEY, JSON.stringify(tokens))
}

export function clearTokens() {
  localStorage.removeItem(TOKENS_KEY)
}

export const api = axios.create({ baseURL: BASE_URL })

api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const tokens = getTokens()
  if (tokens?.access_token) {
    config.headers.set('Authorization', `Bearer ${tokens.access_token}`)
  }
  return config
})

let refrescando: Promise<Tokens> | null = null

async function refrescarTokens(): Promise<Tokens> {
  const actuales = getTokens()
  if (!actuales) throw new Error('No hay refresh token disponible')
  const { data } = await axios.post<Tokens>(`${BASE_URL}/api/auth/refresh`, {
    refresh_token: actuales.refresh_token,
  })
  setTokens(data)
  return data
}

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const original = error.config as (InternalAxiosRequestConfig & { _retried?: boolean }) | undefined
    if (error.response?.status === 401 && original && !original._retried && getTokens()) {
      original._retried = true
      try {
        refrescando ??= refrescarTokens()
        const tokens = await refrescando
        refrescando = null
        original.headers.set('Authorization', `Bearer ${tokens.access_token}`)
        return api.request(original)
      } catch {
        clearTokens()
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  },
)
