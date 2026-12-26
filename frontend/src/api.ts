export type Role = 'gestionnaire' | 'livreur' | 'client'
export type Status = 'cree' | 'collecte' | 'enstock' | 'entransit' | 'livre'
export type Priority = 'basse' | 'normale' | 'haute'
export type User = { id: number; email: string; role: Role; client_expediteur_id: number | null; livreur_id: number | null; created_at: string }
export type Parcel = {
  id: number; NumeroSuivi: string; Description: string | null; poids: string;
  Status: Status; Priorite: Priority; Villedestination: string; Datecreation: string;
  Cheminpreuvelivraison: string | null; expediteur_id: number; destinataire_id: number | null;
  zone_id: number; livreur_id: number | null;
}
export type History = { id: number; statut: Status; date_changement: string; commentaire: string | null; colis_id: number }
export type Dashboard = { total: number; a_affecter: number; par_statut: Record<Status, number> }
export type Tracking = { numero_suivi: string; statut: Status; historique: Pick<History, 'statut' | 'date_changement'>[] }
export type Reference = { id: number; nom: string; prenom?: string; email?: string; telephone?: string; adresse?: string; vehicule?: string; code_postal?: string; zone_id?: number; owner_id?: number | null }
export type ListResult<T> = { items: T[]; total: number }

const apiRoot = String(import.meta.env.VITE_API_URL || '').replace(/\/+$/, '')
export const publicTracking = import.meta.env.VITE_PUBLIC_TRACKING === 'true'
const sessionKey = 'smartlogi.session'

export const tokenStore = {
  read: () => sessionStorage.getItem(sessionKey),
  write(token: string) { sessionStorage.setItem(sessionKey, token) },
  clear() { sessionStorage.removeItem(sessionKey) },
}

export class ApiError extends Error {
  constructor(public status: number, message: string) { super(message) }
}

function errorMessage(value: unknown, status: number) {
  if (typeof value === 'string') return value
  if (Array.isArray(value)) return value.map((entry) => {
    const field = entry.loc?.at(-1)
    return field ? String(field) + ' · ' + String(entry.msg) : String(entry.msg)
  }).join(' ')
  return 'La requête a échoué (HTTP ' + status + ').'
}

async function send(path: string, init?: RequestInit, anonymous = false): Promise<Response> {
  const token = anonymous ? null : tokenStore.read()
  const headers = new Headers(init?.headers)
  if (token) headers.set('Authorization', 'Bearer ' + token)
  if (typeof init?.body === 'string') headers.set('Content-Type', 'application/json')
  let response: Response
  try {
    response = await fetch(apiRoot + path, { ...init, headers })
  } catch {
    throw new ApiError(0, 'Impossible de joindre le serveur SmartLogi.')
  }
  if (response.ok) return response
  if (response.status === 401 && token && token === tokenStore.read()) {
    window.dispatchEvent(new Event('smartlogi-session-ended'))
  }
  const payload = await response.json().catch(() => null)
  throw new ApiError(response.status, errorMessage(payload?.detail, response.status))
}

export async function api<T>(path: string, init?: RequestInit, anonymous = false): Promise<T> {
  const response = await send(path, init, anonymous)
  return (response.status === 204 ? undefined : await response.json()) as T
}

export async function list<T>(path: string, params: Record<string, string | number | undefined> = {}): Promise<ListResult<T>> {
  const search = new URLSearchParams()
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== '') search.set(key, String(value))
  }
  const response = await send(path + (search.size ? '?' + search.toString() : ''))
  const items = await response.json() as T[]
  return { items, total: Number(response.headers.get('X-Total-Count') ?? items.length) }
}

export function json(method: string, body: unknown): RequestInit {
  return { method, body: JSON.stringify(body) }
}

export function downloadProof(id: number) {
  return send('/api/colis/' + id + '/preuve').then(async (response) => {
    const blob = await response.blob()
    const href = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = href
    link.download = response.headers.get('Content-Disposition')?.match(/filename="([^"]+)"/)?.[1] ?? ('preuve-' + id)
    link.click()
    window.setTimeout(() => URL.revokeObjectURL(href), 1000)
  })
}

export const roles: Record<Role, string> = { gestionnaire: 'Gestionnaire', livreur: 'Livreur', client: 'Client expéditeur' }
export const statuses: Record<Status, string> = {
  cree: 'Créé', collecte: 'Collecté', enstock: 'En stock', entransit: 'En transit', livre: 'Livré',
}
export const priorities: Record<Priority, string> = { basse: 'Basse', normale: 'Normale', haute: 'Haute' }
export const statusOrder = Object.keys(statuses) as Status[]

export function dateLabel(date: string) {
  const value = /Z$|[+-]\d\d:\d\d$/.test(date) ? date : date + 'Z'
  return new Intl.DateTimeFormat('fr-MA', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(value))
}

export function errorText(error: unknown) {
  return error instanceof Error ? error.message : 'Une erreur est survenue.'
}
