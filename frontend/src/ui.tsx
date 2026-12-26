import { useEffect, useRef, type ReactNode } from 'react'
import { AlertCircle, ArrowLeft, ArrowRight, Box, CheckCircle2, LoaderCircle, PackageOpen, X } from 'lucide-react'
import { Link } from 'react-router-dom'
import { dateLabel, errorText, priorities, statuses, type History, type Priority, type Status } from './api'

export function Brand() {
  return <div className="brand"><span className="brand-icon"><Box size={23} strokeWidth={2} /></span><span>Smart<span>Logi</span></span></div>
}

export function PageHeader({ title, description, actions }: { title: string; description?: string; actions?: ReactNode }) {
  return <header className="page-title"><div><h1>{title}</h1>{description && <p>{description}</p>}</div>{actions && <div className="title-actions">{actions}</div>}</header>
}

export function Loading({ label = 'Chargement…' }: { label?: string }) {
  return <div className="feedback" role="status"><LoaderCircle size={23} className="spin" />{label}</div>
}

export function ErrorBox({ error, retry }: { error: unknown; retry?: () => void }) {
  return <div className="notice error" role="alert"><AlertCircle size={18} /><span>{errorText(error)}</span>{retry && <button className="btn small secondary" onClick={retry}>Réessayer</button>}</div>
}

export function Success({ children }: { children: ReactNode }) {
  return <div className="notice success" role="status"><CheckCircle2 size={18} />{children}</div>
}

export function Empty({ title, detail, action }: { title: string; detail?: string; action?: ReactNode }) {
  return <div className="empty"><span><PackageOpen size={25}/></span><h3>{title}</h3>{detail && <p>{detail}</p>}{action}</div>
}

export function Badge({ status, priority }: { status?: Status; priority?: Priority }) {
  if (status) return <span className={'badge status-' + status}><i />{statuses[status]}</span>
  return priority ? <span className={'badge priority-' + priority}>{priorities[priority]}</span> : null
}

export function Pager({ page, total, size, setPage }: { page: number; total: number; size: number; setPage: (page: number) => void }) {
  const start = total ? page * size + 1 : 0
  return <div className="pager">
    <span>{start}–{Math.min((page + 1) * size, total)} sur {total}</span>
    <div><button type="button" className="icon-button" aria-label="Page précédente" disabled={!page} onClick={() => setPage(page - 1)}><ArrowLeft size={17}/></button>
      <button type="button" className="icon-button" aria-label="Page suivante" disabled={(page + 1) * size >= total} onClick={() => setPage(page + 1)}><ArrowRight size={17}/></button></div>
  </div>
}

export function Timeline({ events }: { events: Pick<History, 'statut' | 'date_changement'>[] & { commentaire?: string | null }[] }) {
  if (!events.length) return <Empty title="Aucun événement enregistré"/>
  return <ol className="timeline">{events.map((event,index) => <li key={index}><i/><div><strong>{statuses[event.statut]}</strong><small>{dateLabel(event.date_changement)}</small>{event.commentaire && <p>{event.commentaire}</p>}</div></li>)}</ol>
}

export function Modal({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
  const dialog = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const current = dialog.current
    current?.showModal()
    return () => current?.close()
  }, [])
  return <dialog ref={dialog} className="modal" aria-label={title} onCancel={(event) => { event.preventDefault(); onClose() }}>
    <div className="modal-heading"><h2>{title}</h2><button className="icon-button" aria-label="Fermer" onClick={onClose}><X size={20}/></button></div>
    {children}
  </dialog>
}

export function BackLink({ to, children }: { to: string; children: ReactNode }) {
  return <Link className="back-link" to={to}><ArrowLeft size={16}/>{children}</Link>
}
