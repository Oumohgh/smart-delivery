import { useState, type FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Controller, useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Box, Download, FileCheck2, FileUp, MapPin, MessageCircle, Pencil, Plus, Truck } from 'lucide-react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api, dateLabel, downloadProof, json, list, priorities, statusOrder, statuses, type History, type Parcel, type Priority, type Reference } from './api'
import { useAuth } from './auth'
import { useDebounced } from './parcels'
import { BackLink, Badge, ErrorBox, Loading, PageHeader, Success, Timeline } from './ui'

type LookupProps = { label: string; path: string; value: string; onChange: (value: string) => void; optional?: boolean; zoneId?: number }

export function Lookup({ label, path, value, onChange, optional, zoneId }: LookupProps) {
  const [search, setSearch] = useState('')
  const q = useDebounced(search)
  const { data, error, isPending } = useQuery({
    queryKey: ['reference-options', path, q, zoneId],
    queryFn: () => list<Reference>(path, { q, limit: 100, sort: 'nom', zone_id: zoneId }),
  })
  const rows = data?.items.filter(row => zoneId === undefined || zoneId === row.zone_id) ?? []
  return <div className="lookup">
    <label>{label}<select value={value} onChange={(e) => onChange(e.target.value)} required={!optional} disabled={isPending && !value}>
      <option value="">{optional ? 'Aucun' : 'Sélectionner'}</option>
      {value && !rows.some((row) => String(row.id) === value) && <option value={value}>Profil #{value}</option>}
      {rows.map((row) => <option key={row.id} value={row.id}>{[row.nom, row.prenom, row.code_postal].filter(Boolean).join(' ')}</option>)}
    </select></label>
    <input className="lookup-search" aria-label={'Rechercher · ' + label} value={search} onChange={(e) => setSearch(e.target.value)} placeholder={'Rechercher · ' + label.toLowerCase()}/>
    {error && <ErrorBox error={error}/>}
  </div>
}

function useParcelChange<T>(parcelId: number, action: (value: T) => Promise<unknown>) {
  const cache = useQueryClient()
  return useMutation({ mutationFn: action, onSuccess: async () => {
    await Promise.all([cache.invalidateQueries({ queryKey: ['colis'] }), cache.invalidateQueries({ queryKey: ['dashboard'] }),
      cache.invalidateQueries({ queryKey: ['historique', parcelId] })])
  } })
}

function ParcelActions({ parcel, manager }: { parcel: Parcel; manager: boolean }) {
  const root = '/api/colis/' + parcel.id
  const [comment, setComment] = useState('')
  const next = statusOrder[statusOrder.indexOf(parcel.Status) + 1]
  const assign = useParcelChange(parcel.id, (driver: string) => api(root + '/assignation', json('PATCH', { livreur_id: driver ? Number(driver) : null })))
  const priority = useParcelChange(parcel.id, (value: string) => api(root + '/priorite', json('PATCH', { priorite: value })))
  const transition = useParcelChange(parcel.id, () => api(root + '/statut', json('PATCH', { statut: next, commentaire: comment.trim() || null })))
  const [driver, setDriver] = useState(parcel.livreur_id?.toString() ?? '')
  const [newPriority, setNewPriority] = useState(parcel.Priorite)
  const mutationError = assign.error || priority.error || transition.error

  return <section className="panel detail-panel"><div className="panel-heading"><h2>Actions sur le colis</h2></div>
    {mutationError && <ErrorBox error={mutationError}/>}
    {(assign.isSuccess || priority.isSuccess || transition.isSuccess) && <Success>Changement enregistré.</Success>}
    {manager && <div className="action-fields">
      {parcel.Status !== 'livre' && <form className="form-stack" onSubmit={(e) => { e.preventDefault(); assign.mutate(driver) }}>
        <Lookup label="Livreur de la zone" path="/api/livreurs/" zoneId={parcel.zone_id} value={driver} onChange={setDriver} optional={parcel.Status === 'cree'}/>
        <button className="btn secondary" disabled={assign.isPending || (!driver && parcel.Status !== 'cree')}><Truck size={17}/>{assign.isPending ? 'Enregistrement…' : 'Enregistrer l’affectation'}</button>
      </form>}
      <form className="form-stack" onSubmit={(e) => { e.preventDefault(); priority.mutate(newPriority) }}>
        <label>Priorité<select value={newPriority} onChange={(e) => setNewPriority(e.target.value as Priority)}>
          {Object.entries(priorities).map(([key, value]) => <option key={key} value={key}>{value}</option>)}
        </select></label><button className="btn secondary" disabled={priority.isPending}>Mettre à jour la priorité</button>
      </form>
    </div>}
    {next && (parcel.livreur_id ? <form className="form-stack status-form" onSubmit={(e) => {
      e.preventDefault()
      transition.mutate(undefined, { onSuccess: () => setComment('') })
    }}>
      <label>Commentaire de livraison <small>Facultatif</small><textarea value={comment} maxLength={150} onChange={(e) => setComment(e.target.value)} rows={2} placeholder="Ajouter une note à l’historique"/></label>
      <button className="btn primary" disabled={transition.isPending}>{transition.isPending ? 'Enregistrement…' : 'Passer à « ' + statuses[next] + ' »'}</button>
    </form> : <div className="notice">Affectez un livreur pour démarrer la collecte.</div>)}
    {!next && !manager && <p className="muted">Ce colis est livré. Son cycle est terminé.</p>}
  </section>
}

function ProofPanel({ parcel, writer }: { parcel: Parcel; writer: boolean }) {
  const [file, setFile] = useState<File | null>(null)
  const upload = useParcelChange(parcel.id, (proof: File) => {
    const body = new FormData()
    body.append('fichier', proof)
    return api('/api/colis/' + parcel.id + '/preuve', { method: 'POST', body })
  })
  const download = useMutation({ mutationFn: () => downloadProof(parcel.id) })
  const submit = (event: FormEvent) => { event.preventDefault(); if (file) upload.mutate(file, { onSuccess: () => setFile(null) }) }
  return <section className="panel detail-panel"><div className="panel-heading"><h2><FileCheck2 size={19}/> Preuve de livraison</h2></div>
    {(upload.error || download.error) && <ErrorBox error={upload.error || download.error}/>}
    {upload.isSuccess && <Success>Preuve de livraison enregistrée.</Success>}
    {parcel.Cheminpreuvelivraison ? <button className="btn secondary" type="button" onClick={() => download.mutate()} disabled={download.isPending}><Download size={17}/> Télécharger la preuve</button>
      : writer && parcel.Status === 'livre' ? <form className="form-stack" onSubmit={submit}>
        <label>Justificatif <small>JPEG, PNG ou PDF · 5 Mio maximum</small><input type="file" accept="image/png,image/jpeg,application/pdf,.jpg,.jpeg,.png,.pdf" required onChange={(e) => setFile(e.target.files?.[0] || null)}/></label>
        <button className="btn secondary" disabled={!file || upload.isPending}><FileUp size={17}/> {upload.isPending ? 'Dépôt en cours…' : 'Déposer la preuve'}</button>
      </form> : <p className="muted">Aucune preuve enregistrée.</p>}
  </section>
}

export function ParcelDetail() {
  const { id } = useParams()
  const { user } = useAuth()
  const parcelId = Number(id)
  const query = useQuery({ queryKey: ['colis', parcelId], queryFn: () => api<Parcel>('/api/colis/' + parcelId), enabled: Number.isInteger(parcelId) && parcelId > 0 })
  const history = useQuery({ queryKey: ['historique', parcelId], queryFn: () => api<History[]>('/api/colis/' + parcelId + '/historique'), enabled: Boolean(query.data) })
  if (!parcelId || !Number.isInteger(parcelId) || parcelId < 0) return <ErrorBox error="Identifiant de colis invalide."/>
  if (query.isPending) return <Loading/>
  if (query.error || !query.data) return <><BackLink to="/colis">Retour aux colis</BackLink><ErrorBox error={query.error} retry={() => void query.refetch()}/></>
  const parcel = query.data
  const manager = user?.role === 'gestionnaire'
  const writer = manager || user?.role === 'livreur'
  return <><BackLink to="/colis">Retour aux colis</BackLink>
    <PageHeader title="Détail du colis" description={parcel.NumeroSuivi} actions={<>
      <Link to={'/assistant?colis=' + parcel.id} className="btn secondary"><MessageCircle size={17}/> Assistant IA</Link>
      {manager && <Link to={'/colis/' + parcel.id + '/modifier'} className="btn primary"><Pencil size={17}/> Modifier</Link>}
    </>}/>
    <div className="detail-layout"><div className="detail-column">
      <section className="panel detail-panel"><div className="panel-heading"><h2><Box size={20}/> Informations</h2><Badge status={parcel.Status}/></div>
        <dl className="detail-grid"><div><dt>Description</dt><dd>{parcel.Description || 'Non renseignée'}</dd></div>
          <div><dt>Destination</dt><dd><MapPin size={16}/>{parcel.Villedestination}</dd></div>
          <div><dt>Poids</dt><dd>{Number(parcel.poids).toLocaleString('fr-MA')} kg</dd></div>
          <div><dt>Priorité</dt><dd><Badge priority={parcel.Priorite}/></dd></div>
          <div><dt>Créé le</dt><dd>{dateLabel(parcel.Datecreation)}</dd></div>
          <div><dt>Affectation</dt><dd>{parcel.livreur_id ? 'Livreur #' + parcel.livreur_id : 'En attente'}</dd></div>
        </dl>
      </section>
      {writer && <ParcelActions parcel={parcel} manager={manager}/>}
      <ProofPanel parcel={parcel} writer={writer}/>
    </div><section className="panel detail-panel"><div className="panel-heading"><h2>Historique de livraison</h2></div>
        {history.isPending && <Loading/>}{history.error && <ErrorBox error={history.error} retry={() => void history.refetch()}/>}
        {history.data && <Timeline events={history.data}/>}
    </section></div>
  </>
}

const parcelSchema = z.object({
  description: z.string().trim().min(3).max(150),
  poids: z.string().regex(/^\d+(\.\d{1,2})?$/, 'Précisez le poids avec deux décimales maximum.').refine((v) => Number(v) > 0 && Number(v) < 100_000_000, 'Le poids doit être positif.'),
  ville_destination: z.string().trim().min(2).max(100), priorite: z.enum(['basse','normale','haute']),
  destinataire_id: z.string().min(1, 'Sélectionnez le destinataire.'),
  zone_id: z.string().min(1, 'Sélectionnez la zone.'),
  client_expediteur_id: z.string(),
})

function ParcelEditor({ existing }: { existing?: Parcel }) {
  const { user } = useAuth()
  const manager = user?.role === 'gestionnaire'
  const navigate = useNavigate()
  const cache = useQueryClient()
  const { register, handleSubmit, control, formState: { errors } } = useForm({
    resolver: zodResolver(parcelSchema),
    defaultValues: {
      description: existing?.Description ?? '', poids: existing?.poids ?? '',
      ville_destination: existing?.Villedestination ?? '', priorite: existing?.Priorite ?? 'normale',
      zone_id: existing?.zone_id.toString() ?? '', destinataire_id: existing?.destinataire_id?.toString() ?? '',
      client_expediteur_id: (existing?.expediteur_id ?? user?.client_expediteur_id)?.toString() ?? '',
    },
  })
  const save = useMutation({ mutationFn: (values: z.infer<typeof parcelSchema>) => {
    if (manager && !values.client_expediteur_id) throw new Error('Sélectionnez un expéditeur.')
    const payload = { ...values, destinataire_id: Number(values.destinataire_id), zone_id: Number(values.zone_id),
      client_expediteur_id: values.client_expediteur_id ? Number(values.client_expediteur_id) : null,
      ...(existing && { statut: existing.Status, livreur_id: existing.livreur_id }) }
    return api<Parcel>(existing ? '/api/colis/' + existing.id : '/api/colis/', json(existing ? 'PUT' : 'POST', payload))
  }, onSuccess: async (parcel) => {
    await Promise.all([cache.invalidateQueries({ queryKey: ['colis'] }), cache.invalidateQueries({ queryKey: ['dashboard'] })])
    navigate('/colis/' + parcel.id)
  } })
  const frozen = existing && existing.Status !== 'cree'
  return <section className="panel editor-panel"><form className="form-stack" onSubmit={handleSubmit((values) => save.mutate(values))}>
    {save.error && <ErrorBox error={save.error}/>}
    <label>Description<textarea rows={3} maxLength={150} placeholder="Contenu ou référence de l’envoi" {...register('description')}/>{errors.description && <small className="field-error">Saisissez une description de 3 à 150 caractères.</small>}</label>
    <div className="form-grid">
      <label>Poids (kg)<input type="number" min="0.01" step="0.01" placeholder="0,00" {...register('poids')}/>{errors.poids && <small className="field-error">{errors.poids.message}</small>}</label>
      <label>Ville de destination<input placeholder="Ex. Casablanca" maxLength={100} {...register('ville_destination')}/>{errors.ville_destination && <small className="field-error">Saisissez une ville de destination.</small>}</label>
      <label>Priorité<select {...register('priorite')}>{Object.entries(priorities).map(([key, value]) => <option key={key} value={key}>{value}</option>)}</select></label>
      {!frozen && <Controller control={control} name="zone_id" render={({ field }) => <Lookup label="Zone" path="/api/zones/" value={field.value} onChange={field.onChange}/>}/>}
      {!frozen && manager && <Controller control={control} name="client_expediteur_id" render={({ field }) => <Lookup label="Expéditeur" path="/api/clients/" value={field.value} onChange={field.onChange}/>}/>}
      {!frozen && <Controller control={control} name="destinataire_id" render={({ field }) => <Lookup label="Destinataire" path="/api/destinataires/" value={field.value} onChange={field.onChange}/>}/>}
    </div>
    {(errors.zone_id || errors.destinataire_id) && <div className="field-error">{errors.zone_id?.message || errors.destinataire_id?.message}</div>}
    {!frozen && <Link to="/destinataires" className="inline-link">Gérer les destinataires</Link>}
    <div className="form-actions"><Link to={existing ? '/colis/' + existing.id : '/colis'} className="btn secondary">Annuler</Link><button className="btn primary" disabled={save.isPending}>{!existing && <Plus size={17}/>}
      {save.isPending ? 'Enregistrement…' : existing ? 'Enregistrer' : 'Créer le colis'}</button></div>
  </form></section>
}

export function ParcelForm({ edit = false }: { edit?: boolean }) {
  const { id } = useParams()
  const query = useQuery({ queryKey: ['colis', Number(id)], queryFn: () => api<Parcel>('/api/colis/' + id), enabled: edit && Boolean(id) })
  if (edit && query.isPending) return <Loading/>
  if (edit && query.error) return <ErrorBox error={query.error}/>
  return <><BackLink to={edit ? '/colis/' + id : '/colis'}>Retour</BackLink>
    <PageHeader title={edit ? 'Modifier le colis' : 'Nouveau colis'} description={edit ? query.data?.NumeroSuivi : 'Le numéro de suivi est généré automatiquement.'}/>
    <ParcelEditor key={id ?? 'new'} existing={edit ? query.data : undefined}/>
  </>
}
