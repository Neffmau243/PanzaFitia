import axios, {
  AxiosHeaders,
  type AxiosError,
  type AxiosRequestConfig,
  type InternalAxiosRequestConfig,
} from 'axios'
import {
  ALLOWED_IMAGE_TYPES,
  API_ROUTES,
  DEFAULT_API_BASE_URL,
  IMAGE_UPLOAD_FIELD,
  type ApiError,
  type TokenResponseDTO,
} from '@/contracts/panzaBackend'

type QueryValue = string | number | boolean | null | undefined

type RequestOptions = {
  method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE'
  body?: unknown
  query?: Record<string, QueryValue>
  headers?: HeadersInit
  skipAuth?: boolean
  skipRefresh?: boolean
  signal?: AbortSignal
}

type PanzaAxiosRequestConfig = AxiosRequestConfig & {
  skipAuth?: boolean
}

type PanzaInternalAxiosRequestConfig = InternalAxiosRequestConfig & {
  skipAuth?: boolean
}

type JwtPayload = {
  exp?: number
}

export type StoredSession = {
  accessToken: string
  refreshToken: string
  user: TokenResponseDTO['user']
}

const ACCESS_TOKEN_KEY = 'panza.access_token'
const REFRESH_TOKEN_KEY = 'panza.refresh_token'
const USER_KEY = 'panza.user'
const ACCESS_TOKEN_REFRESH_SKEW_MS = 30_000

export class ApiClientError extends Error {
  status: number
  code: string
  details?: unknown

  constructor(status: number, payload: ApiError) {
    super(payload.error.message)
    this.name = 'ApiClientError'
    this.status = status
    this.code = payload.error.code
    this.details = payload.error.details
  }
}

export function getApiBaseUrl() {
  const apiBaseUrl = import.meta.env.VITE_API_BASE_URL?.trim() || DEFAULT_API_BASE_URL
  return apiBaseUrl.replace(/\/+$/, '')
}

function isApiError(payload: unknown): payload is ApiError {
  if (!payload || typeof payload !== 'object' || !('error' in payload)) {
    return false
  }

  const error = (payload as { error?: unknown }).error
  return (
    !!error &&
    typeof error === 'object' &&
    typeof (error as { code?: unknown }).code === 'string' &&
    typeof (error as { message?: unknown }).message === 'string'
  )
}

function createSessionExpiredError() {
  return new ApiClientError(401, {
    error: {
      code: 'session_expired',
      message: 'Tu sesión expiró. Inicia sesión de nuevo para continuar.',
    },
  })
}

function decodeJwtPayload(token: string): JwtPayload | null {
  const payload = token.split('.')[1]
  if (!payload) {
    return null
  }

  try {
    const base64 = payload.replace(/-/g, '+').replace(/_/g, '/')
    const padded = base64.padEnd(Math.ceil(base64.length / 4) * 4, '=')
    return JSON.parse(window.atob(padded)) as JwtPayload
  } catch {
    return null
  }
}

function isAccessTokenExpiring(token: string) {
  const expiresAtSeconds = decodeJwtPayload(token)?.exp
  if (!expiresAtSeconds) {
    return false
  }

  return expiresAtSeconds * 1000 - Date.now() <= ACCESS_TOKEN_REFRESH_SKEW_MS
}

export const axiosClient = axios.create({
  baseURL: getApiBaseUrl(),
  timeout: 30000,
})

axiosClient.interceptors.request.use((config: PanzaInternalAxiosRequestConfig) => {
  if (!config.skipAuth) {
    const token = sessionStorage.getAccessToken()
    if (token) {
      config.headers = AxiosHeaders.from(config.headers)
      config.headers.set('Authorization', `Bearer ${token}`)
    }
  }

  return config
})

export const sessionStorage = {
  getAccessToken() {
    return localStorage.getItem(ACCESS_TOKEN_KEY)
  },

  getRefreshToken() {
    return localStorage.getItem(REFRESH_TOKEN_KEY)
  },

  getSession(): StoredSession | null {
    const accessToken = localStorage.getItem(ACCESS_TOKEN_KEY)
    const refreshToken = localStorage.getItem(REFRESH_TOKEN_KEY)
    const rawUser = localStorage.getItem(USER_KEY)

    if (!accessToken || !refreshToken || !rawUser) {
      return null
    }

    try {
      return {
        accessToken,
        refreshToken,
        user: JSON.parse(rawUser) as TokenResponseDTO['user'],
      }
    } catch {
      this.clear()
      return null
    }
  },

  setFromTokenResponse(response: TokenResponseDTO) {
    localStorage.setItem(ACCESS_TOKEN_KEY, response.access_token)
    localStorage.setItem(REFRESH_TOKEN_KEY, response.refresh_token)
    localStorage.setItem(USER_KEY, JSON.stringify(response.user))
  },

  clear() {
    localStorage.removeItem(ACCESS_TOKEN_KEY)
    localStorage.removeItem(REFRESH_TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
  },
}

function createNetworkError(error: AxiosError) {
  if (error.code === 'ECONNABORTED') {
    return new Error('La solicitud a la API de Panza tardó demasiado. Inténtalo de nuevo.')
  }

  return new Error(`No se pudo conectar con la API de Panza en ${getApiBaseUrl()}.`)
}

async function refreshSession() {
  const refreshToken = sessionStorage.getRefreshToken()
  if (!refreshToken) {
    return null
  }

  const response = await axiosClient.request<TokenResponseDTO>({
    url: API_ROUTES.auth.refresh,
    method: 'POST',
    data: { refresh_token: refreshToken },
    skipAuth: true,
    validateStatus: () => true,
  } as PanzaAxiosRequestConfig)

  if (response.status < 200 || response.status >= 300 || !response.data) {
    sessionStorage.clear()
    return null
  }

  const tokenResponse = response.data
  sessionStorage.setFromTokenResponse(tokenResponse)
  return tokenResponse
}

async function refreshSessionIfNeeded(options: RequestOptions) {
  if (options.skipAuth || options.skipRefresh) {
    return
  }

  const accessToken = sessionStorage.getAccessToken()
  if (!accessToken || !isAccessTokenExpiring(accessToken)) {
    return
  }

  const nextSession = await refreshSession()
  if (!nextSession) {
    throw createSessionExpiredError()
  }
}

export async function apiRequest<T>(path: string, options: RequestOptions = {}): Promise<T> {
  await refreshSessionIfNeeded(options)

  const headers: Record<string, string> = {}
  new Headers(options.headers).forEach((value, key) => {
    headers[key] = value
  })

  if (options.body !== undefined && !(options.body instanceof FormData)) {
    headers['Content-Type'] = 'application/json'
  }

  let response

  try {
    response = await axiosClient.request<T>({
      url: path,
      method: options.method ?? 'GET',
      headers,
      params: options.query,
      data: options.body,
      signal: options.signal,
      skipAuth: options.skipAuth,
      validateStatus: () => true,
    } as PanzaAxiosRequestConfig)
  } catch (error) {
    if (axios.isAxiosError(error)) {
      if (error.response?.data && isApiError(error.response.data)) {
        throw new ApiClientError(error.response.status, error.response.data)
      }

      throw createNetworkError(error)
    }

    throw error
  }

  const payload = response.data

  if (response.status === 401 && !options.skipAuth && !options.skipRefresh) {
    const nextSession = await refreshSession()
    if (nextSession) {
      return apiRequest<T>(path, { ...options, skipRefresh: true })
    }
    throw createSessionExpiredError()
  }

  if (response.status < 200 || response.status >= 300) {
    if (isApiError(payload)) {
      if (payload.error.code === 'user_disabled') {
        sessionStorage.clear()
      }
      throw new ApiClientError(response.status, payload)
    }

    throw new Error(`Request failed with status ${response.status}`)
  }

  return payload as T
}

export function createImageFormData(file: File) {
  if (!ALLOWED_IMAGE_TYPES.includes(file.type as (typeof ALLOWED_IMAGE_TYPES)[number])) {
    throw new Error('Solo se permiten imágenes JPG, PNG o WEBP.')
  }

  const formData = new FormData()
  formData.set(IMAGE_UPLOAD_FIELD, file)
  return formData
}
