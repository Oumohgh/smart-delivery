import { useEffect, useState } from 'react'
import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { ArrowDownUp, ArrowRight, Box, CircleCheck, Clock3, MapPin, PackageCheck, Plus, Search, Truck } from 'lucide-react'
import { Link, useSearchParams } from 'react-router-dom'
import { api, dateLabel, list, priorities, statusOrder, statuses, type Dashboard, type Parcel, type Status } from './api'
import { useAuth } from './auth'
import { Badge, Empty, ErrorBox, Loading, PageHeader, Pager } from './ui'

export function useDebounced<T>(value: T, delay = 250) {
  const [debounced, setDebounced] = useState(value)
  useEffect(() => {
    const timeout = window.setTimeout(() => setDebounced(value), delay)
    return () => window.clearTimeout(timeout)
  }, [value, delay])
  return debounced
}

export function ParcelTable({ rows }: { rows: Parcel[] }) {
  return <div className="table-scroll"><table className="data-table parcel-table">
    <thead><tr><th>Colis</th><th>Destination</th><th>Statut</th><th>Priorité</th><th>Création</th><th><span className="sr-only">Détail</span></th></tr></thead>
    <tbody>{rows.map((row) => <tr key={row.id}>
      <td><Link className="table-primary parcel-ref" to={'/colis/' + row.id}>{row.NumeroSuivi}</Link>{row.Description && <small className="table-secondary">{row.Description}</small>}</td>
      <td><span className="with-icon"><MapPin size={14}/>{row.Villedestination}</span></td>
      <td><Badge status={row.Status}/></td><td><Badge priority={row.Priorite}/></td>
      <td className="date-cell">{dateLabel(row.Datecreation)}</td>
      <td><Link to={'/colis/' + row.id} className="icon-button table-action" aria-label={'Ouvrir ' + row.NumeroSuivi}><ArrowRight size={17}/></Link></td>
    </tr>)}</tbody>
  </table></div>
}

export function DashboardPage() {
  const stats = useQuery({ queryKey: ['dashboard'], queryFn: () => api<Dashboard>('/api/colis/statistiques') })
  const recent = useQuery({ queryKey: ['colis','recent'], queryFn: () => list<Parcel>('/api/colis/', { limit: 5, sort: 'date', order: 'desc' }) })
  const summary = stats.data
  const cards = [
    { title: 'Total colis', value: summary?.total, icon: Box, tone: 'green', route: '/colis' },
    { title: 'À affecter', value: summary?.a_affecter, icon: Clock3, tone: 'amber', route: '/colis?statut=cree' },
    { title: 'En transit', value: summary?.par_statut.entransit, icon: Truck, tone: 'blue', route: '/colis?statut=entransit' },
    { title: 'Livrés', value: summary?.par_statut.livre, icon: CircleCheck, tone: 'lime', route: '/colis?statut=livre' },
  ]
  const max = Math.max(1, ...Object.values(summary?.par_statut ?? {}))
  const ratio = summary?.total ? Math.round((summary.par_statut.livre / summary.total) * 100) : 0

  return <><PageHeader title="Vue d’ensemble" description="Suivez vos opérations de livraison et vos colis en cours." actions={
    <Link className="btn primary" to="/colis/nouveau"><Plus size={18}/> Nouveau colis</Link>
  }/>
    {stats.isPending && <Loading label="Chargement des indicateurs…"/>}{stats.error && <ErrorBox error={stats.error} retry={() => void stats.refetch()}/>}
    {summary && <>
      <div className="metric-grid">{cards.map(({ title, value, icon: Icon, tone, route }) => <Link to={route} className="metric panel" key={title}>
        <div className="metric-top"><span className={'metric-icon ' + tone}><Icon size={20}/></span><ArrowRight size={16}/></div>
        <span className="metric-title">{title}</span><strong>{value?.toLocaleString('fr-MA')}</strong>
      </Link>)}</div>
      <div className="analysis-grid">
        <section className="panel distribution"><div className="panel-heading"><div><h2>Répartition par statut</h2><p>Nombre de colis à chaque étape</p></div><span className="chart-indicator"><i/> Colis</span></div>
          <div className="bar-chart">{statusOrder.map((status) => <div className="bar-row" key={status}>
            <span>{statuses[status]}</span><div className="bar-track"><div className={'bar-fill fill-' + status} style={{ width: (summary.par_statut[status] * 100 / max) + '%' }}/></div><strong>{summary.par_statut[status]}</strong>
          </div>)}</div>
        </section>
        <section className="panel completion"><div className="panel-heading"><div><h2>Livraison</h2><p>Part des colis livrés</p></div><div className="metric-icon lime"><PackageCheck size={20}/></div></div>
          <div className="ring" style={{ backgroundImage: 'conic-gradient(var(--green) ' + ratio + '%, #eaf0ea ' + ratio + '%)' }}><div><strong>{ratio}%</strong><span>livrés</span></div></div>
          <div className="completion-foot"><span>{summary.par_statut.livre} livrés</span><span>{summary.total - summary.par_statut.livre} en cours</span></div>
        </section>
      </div>
    </>}
    <section className="panel table-panel">
      <div className="panel-heading"><div><h2>Colis récents</h2><p>Les derniers colis enregistrés</p></div><Link className="btn secondary small" to="/colis">Tous les colis <ArrowRight size={15}/></Link></div>
      {recent.isPending && <Loading/>}{recent.error && <ErrorBox error={recent.error} retry={() => void recent.refetch()}/>}
      {recent.data && (recent.data.items.length ? <ParcelTable rows={recent.data.items}/> : <Empty title="Aucun colis enregistré" detail="Les nouveaux colis apparaîtront ici."/>)}
    </section>
  </>
}

export function ParcelsPage() {
  const { user } = useAuth()
  const [searchParams, setSearchParams] = useSearchParams()
  const status = searchParams.get('statut') || ''
  const [q, setQ] = useState('')
  const [city, setCity] = useState('')
  const [priority, setPriority] = useState('')
  const [sort, setSort] = useState('date:desc')
  const [page, setPage] = useState(0)
  const debouncedQuery = useDebounced(q)
  const debouncedCity = useDebounced(city)
  const [sortField, sortOrder] = sort.split(':')
  const size = 12
  const canCreate = user?.role !== 'livreur'
  const data = useQuery({
    queryKey: ['colis', { page, debouncedQuery, status, priority, debouncedCity, sort }],
    queryFn: () => list<Parcel>('/api/colis/', {
      skip: page * size, limit: size, q: debouncedQuery, statut: status,
      priorite: priority, ville: debouncedCity, sort: sortField, order: sortOrder,
    }),
    placeholderData: keepPreviousData,
  })
  const title = user?.role === 'livreur' ? 'Colis affectés' : user?.role === 'client' ? 'Mes colis' : 'Gestion des colis'
  const setStatus = (newStatus: string) => { setPage(0); setSearchParams(newStatus ? { statut: newStatus } : {}, { replace: true }) }
  return <><PageHeader title={title} description="Consultez les colis, leur statut et leur historique de livraison." actions={canCreate &&
    <Link className="btn primary" to="/colis/nouveau"><Plus size={18}/> Nouveau colis</Link>
  }/>
    <section className="panel table-panel">
      <div className="filter-strip" aria-label="Filtrer par statut">
        <button className={status === '' ? 'active' : ''} onClick={() => setStatus('')}>Tous</button>
        {statusOrder.map((v: Status) => <button className={v === status ? 'active' : ''} key={v} onClick={() => setStatus(v)}>{statuses[v]}</button>)}
      </div>
      <div className="filters">
        <label className="search-input"><Search size={18}/><span className="sr-only">Rechercher les colis</span><input placeholder="Numéro de suivi ou description" value={q} onChange={(e) => { setQ(e.target.value); setPage(0) }}/></label>
        <label><span className="sr-only">Ville de destination</span><input placeholder="Ville" value={city} onChange={(e) => { setCity(e.target.value); setPage(0) }}/></label>
        <label><span className="sr-only">Priorité</span><select value={priority} onChange={(e) => { setPriority(e.target.value); setPage(0) }}><option value="">Toutes les priorités</option>{Object.entries(priorities).map(([key, value]) => <option value={key} key={key}>{value}</option>)}</select></label>
        <label className="sort-input"><ArrowDownUp size={15}/><span className="sr-only">Trier les colis</span><select value={sort} onChange={(e) => { setSort(e.target.value); setPage(0) }}>
          <option value="date:desc">Les plus récents</option><option value="date:asc">Les plus anciens</option><option value="ville:asc">Ville A–Z</option><option value="priorite:desc">Priorité décroissante</option><option value="statut:asc">Étapes de livraison</option>
        </select></label>
      </div>
      {data.isPending && <Loading/>}{data.error && <ErrorBox error={data.error} retry={() => void data.refetch()}/>}
      {data.data && <>
        {data.data.items.length ? <ParcelTable rows={data.data.items}/> : <Empty title="Aucun colis trouvé" detail="Les colis correspondant à ces filtres apparaîtront ici."/>}
        <Pager page={page} total={data.data.total} size={size} setPage={setPage}/>
      </>}
    </section>
  </>
}
