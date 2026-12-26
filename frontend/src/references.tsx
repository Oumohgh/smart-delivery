import { useState, type FormEvent } from 'react'
import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Pencil, Plus, Search, Trash2, UserPlus } from 'lucide-react'
import { api, json, list, type Reference, type Role } from './api'
import { useAuth } from './auth'
import { Lookup } from './parcel-detail'
import { useDebounced } from './parcels'
import { Empty, ErrorBox, Loading, Modal, PageHeader, Pager, Success } from './ui'

type Kind = 'zones' | 'livreurs' | 'clients' | 'destinataires'
type Field = { key: keyof Reference; label: string; type?: string; max?: number; min?: number }
const name: Field = { key: 'nom', label: 'Nom', min: 2, max: 100 }
const firstName: Field = { key: 'prenom', label: 'Prénom', min: 2, max: 100 }
const email: Field = { key: 'email', label: 'Adresse e-mail', type: 'email', max: 255 }
const phone: Field = { key: 'telephone', label: 'Téléphone', type: 'tel', min: 5, max: 20 }
const address: Field = { key: 'adresse', label: 'Adresse', min: 3, max: 255 }
const configs: Record<Kind, { heading: string; singular: string; description: string; fields: Field[] }> = {
  zones: { heading: 'Zones', singular: 'Zone', description: 'Définissez les zones couvertes par votre réseau.', fields: [name, { key: 'code_postal', label: 'Code postal', max: 20 }] },
  livreurs: { heading: 'Livreurs', singular: 'Livreur', description: 'Gérez les livreurs, leurs véhicules et leur zone de livraison.', fields: [name, firstName, phone, { key: 'vehicule', label: 'Véhicule', min: 2, max: 100 }] },
  clients: { heading: 'Expéditeurs', singular: 'Expéditeur', description: 'Consultez et gérez les profils des clients expéditeurs.', fields: [name, firstName, email, phone, address] },
  destinataires: { heading: 'Destinataires', singular: 'Destinataire', description: 'Gérez les coordonnées utilisées pour livrer les colis.', fields: [name, firstName, email, phone, address] },
}

function ReferenceForm({ kind, record, close, saved }: { kind: Kind; record?: Reference; close: () => void; saved: () => void }) {
  const config = configs[kind]
  const { user } = useAuth()
  const [zone, setZone] = useState(record?.zone_id?.toString() ?? '')
  const [owner, setOwner] = useState(record?.owner_id?.toString() ?? '')
  const save = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api<Reference>(
      '/api/' + kind + '/' + (record?.id ?? ''), json(record ? 'PUT' : 'POST', payload)
    ),
    onSuccess: saved,
  })
  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    const values = Object.fromEntries([...form.entries()].map(([key, value]) => [key, String(value).trim()]))
    const extra = kind === 'livreurs' ? { zone_id: Number(zone) } :
      kind === 'destinataires' && user?.role === 'gestionnaire' ? { owner_id: owner ? Number(owner) : null } : {}
    save.mutate({ ...values, ...extra })
  }
  return <Modal title={record ? 'Modifier · ' + config.singular : 'Ajouter · ' + config.singular} onClose={close}>
    <form className="form-stack" onSubmit={submit}>
      {save.error && <ErrorBox error={save.error}/>}
      <div className="form-grid">{config.fields.map(({ key, label, type, min, max }) => <label key={key}>{label}
        <input name={key} type={type || 'text'} defaultValue={record?.[key] ?? ''} required minLength={min} maxLength={max}/>
      </label>)}
        {kind === 'livreurs' && <Lookup label="Zone" value={zone} onChange={setZone} path="/api/zones/"/>}
        {kind === 'destinataires' && user?.role === 'gestionnaire' && <Lookup label="Expéditeur rattaché" value={owner} onChange={setOwner} path="/api/clients/" optional/>}
      </div><div className="form-actions"><button className="btn secondary" type="button" onClick={close}>Annuler</button>
        <button className="btn primary" disabled={save.isPending}>{save.isPending ? 'Enregistrement…' : 'Enregistrer'}</button></div>
    </form>
  </Modal>
}

export function ReferencesPage({ kind }: { kind: Kind }) {
  const config = configs[kind]
  const queryClient = useQueryClient()
  const [filter, setFilter] = useState('')
  const [sort, setSort] = useState('nom')
  const [page, setPage] = useState(0)
  const [edit, setEdit] = useState<Reference | 'new' | null>(null)
  const [remove, setRemove] = useState<Reference | null>(null)
  const [success, setSuccess] = useState('')
  const q = useDebounced(filter)
  const size = 12
  const data = useQuery({ queryKey: ['references', kind, page, q, sort], queryFn: () => list<Reference>('/api/' + kind + '/', {
    skip: page * size, limit: size, q, sort,
  }), placeholderData: keepPreviousData })
  const invalidate = () => Promise.all([
    queryClient.invalidateQueries({ queryKey: ['references', kind] }),
    queryClient.invalidateQueries({ queryKey: ['reference-options','/api/' + kind + '/'] }),
  ])
  const deletion = useMutation({
    mutationFn: (id: number) => api('/api/' + kind + '/' + id, { method: 'DELETE' }),
    onSuccess: async () => {
      if (data.data?.items.length === 1 && page > 0) setPage(page - 1)
      setRemove(null)
      setSuccess('Élément supprimé.')
      await invalidate()
    },
  })
  const columns = kind === 'zones' ? config.fields : config.fields.filter((field) => field.key !== 'prenom')
  return <><PageHeader title={config.heading} description={config.description} actions={
    <button className="btn primary" onClick={() => { setSuccess(''); setEdit('new') }}><Plus size={18}/> Ajouter</button>
  }/>
    {success && <Success>{success}</Success>}
    <section className="panel table-panel"><div className="filters">
      <label className="search-input"><Search size={17}/><span className="sr-only">Rechercher</span><input placeholder="Rechercher" value={filter} onChange={(e) => { setFilter(e.target.value); setPage(0) }}/></label>
      <label><span className="sr-only">Trier par</span><select value={sort} onChange={(e) => { setSort(e.target.value); setPage(0) }}><option value="nom">Trier par nom</option><option value="id">Trier par identifiant</option></select></label>
    </div>
      {data.isPending && <Loading/>}{data.error && <ErrorBox error={data.error} retry={() => void data.refetch()}/>}
      {data.data && <>
        {data.data.items.length ? <div className="table-scroll"><table className="data-table"><thead><tr>
          {columns.map(({ key, label }) => <th key={key}>{label}</th>)}{kind === 'livreurs' && <th>Zone</th>}<th>Actions</th>
        </tr></thead><tbody>{data.data.items.map((row) => <tr key={row.id}>
          {columns.map(({ key }) => <td key={key}>{key === 'nom' ? <strong>{[row.nom, row.prenom].filter(Boolean).join(' ')}</strong> : row[key]}</td>)}
          {kind === 'livreurs' && <td>#{row.zone_id}</td>}
          <td><div className="row-actions"><button className="icon-button" aria-label={'Modifier ' + row.nom} onClick={() => { setSuccess(''); setEdit(row) }}><Pencil size={16}/></button>
            <button className="icon-button danger-text" aria-label={'Supprimer ' + row.nom} onClick={() => { setSuccess(''); deletion.reset(); setRemove(row) }}><Trash2 size={16}/></button></div></td>
        </tr>)}</tbody></table></div> : <Empty title="Aucun résultat" detail="Aucun élément ne correspond à votre recherche."/>}
        <Pager page={page} size={size} total={data.data.total} setPage={setPage}/>
      </>}
    </section>
    {edit && <ReferenceForm kind={kind} record={edit === 'new' ? undefined : edit} close={() => setEdit(null)} saved={() => { setEdit(null); setSuccess('Modifications enregistrées.'); void invalidate() }}/>}
    {remove && <Modal title="Confirmer la suppression" onClose={() => setRemove(null)}>
      <p>Supprimer « {remove.nom} » ?</p>{deletion.error && <ErrorBox error={deletion.error}/>}
      <div className="form-actions"><button className="btn secondary" onClick={() => setRemove(null)}>Annuler</button><button className="btn danger" onClick={() => deletion.mutate(remove.id)} disabled={deletion.isPending}>Supprimer</button></div>
    </Modal>}
  </>
}

export function AccountsPage() {
  const [role, setRole] = useState<Extract<Role, 'client' | 'livreur'>>('client')
  const [profile, setProfile] = useState('')
  const save = useMutation({ mutationFn: (data: unknown) => api('/api/auth/register', json('POST', data)) })
  const create = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const form = event.currentTarget
    const fields = new FormData(form)
    save.mutate({ email: fields.get('email'), password: fields.get('password'), role,
      client_expediteur_id: role === 'client' ? Number(profile) : null, livreur_id: role === 'livreur' ? Number(profile) : null },
    { onSuccess: () => { form.reset(); setProfile('') } })
  }
  return <><PageHeader title="Créer un compte" description="Associez un accès à un profil expéditeur ou livreur existant."/>
    <section className="panel editor-panel"><form className="form-stack" onSubmit={create}>
      {save.error && <ErrorBox error={save.error}/>}
      {save.isSuccess && <Success>Le compte a été créé.</Success>}
      <div className="form-grid"><label>Adresse e-mail<input type="email" required name="email"/></label>
        <label>Mot de passe initial<input type="password" minLength={8} maxLength={128} required name="password" autoComplete="new-password"/></label>
        <label>Rôle<select value={role} onChange={(e) => { setRole(e.target.value as typeof role); setProfile('') }}><option value="client">Client expéditeur</option><option value="livreur">Livreur</option></select></label>
        <Lookup key={role} label={role === 'client' ? 'Profil expéditeur' : 'Profil livreur'} path={role === 'client' ? '/api/clients/' : '/api/livreurs/'} value={profile} onChange={setProfile}/>
      </div><button className="btn primary" disabled={save.isPending || !profile}><UserPlus size={17}/> Créer le compte</button>
    </form></section>
  </>
}
