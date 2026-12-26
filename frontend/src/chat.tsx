import { useEffect, useRef, useState, type FormEvent } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { Link, useSearchParams } from 'react-router-dom'
import { ArrowUp, Bot, Box, MessageCircle, UserRound } from 'lucide-react'
import { api, json, list, type Parcel } from './api'
import { useDebounced } from './parcels'
import { Badge, Empty, ErrorBox, Loading, PageHeader } from './ui'

type Message = { role: 'assistant' | 'user'; text: string; id: number }

function Conversation({ parcel }: { parcel: Parcel }) {
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState<Message[]>([])
  const end = useRef<HTMLDivElement>(null)
  const chat = useMutation({
    mutationFn: (text: string) => api<{ answer: string }>('/api/ai/colis/' + parcel.id + '/ask', json('POST', { question: text })),
    onMutate: (text) => { setMessages((prev) => [...prev, { role: 'user', text, id: prev.length }]); setQuestion('') },
    onSuccess: (result) => setMessages((prev) => [...prev, { role: 'assistant', text: result.answer, id: prev.length }]),
    onError: (_error, text) => setQuestion((current) => current || text),
  })
  useEffect(() => { if (end.current?.parentElement) end.current.parentElement.scrollTop = end.current.parentElement.scrollHeight }, [messages, chat.isPending])
  const submit = (event: FormEvent) => {
    event.preventDefault()
    if (!chat.isPending && question.trim().length >= 3) chat.mutate(question.trim())
  }
  return <section className="panel chat-panel"><div className="chat-top"><div className="with-icon"><Box size={19}/><Link to={'/colis/' + parcel.id}>{parcel.NumeroSuivi}</Link></div><Badge status={parcel.Status}/></div>
    <div className="chat-messages" role="log" aria-live="polite">
      {!messages.length && <div className="chat-welcome"><span className="metric-icon lime"><Bot size={23}/></span><h2>Une question sur ce colis ?</h2><p>Consultez le statut et les étapes enregistrées.</p><button className="btn secondary small" onClick={() => setQuestion('Quel est le statut actuel de ce colis ?')}>Quel est son statut actuel ?</button></div>}
      {messages.map((message) => <div className={'message ' + message.role} key={message.id}><span className="message-icon">{message.role === 'assistant' ? <Bot size={18}/> : <UserRound size={18}/>}</span>
        <div><small>{message.role === 'assistant' ? 'Assistant SmartLogi' : 'Vous'}</small><p>{message.text}</p></div></div>)}
      {chat.isPending && <Loading label="L’assistant prépare sa réponse…"/>}
      <div ref={end}/>
    </div>
    {chat.error && <ErrorBox error={chat.error}/>}
    <form className="chat-form" onSubmit={submit}><label className="sr-only" htmlFor="chat-question">Votre question</label>
      <textarea id="chat-question" value={question} maxLength={2000} onChange={(e) => setQuestion(e.target.value)} placeholder="Écrivez une question sur ce colis…" rows={2}/>
      <button className="btn primary" disabled={chat.isPending || question.trim().length < 3} aria-label="Envoyer"><ArrowUp size={20}/></button></form>
  </section>
}

export function ChatPage() {
  const [params, setParams] = useSearchParams()
  const [search, setSearch] = useState('')
  const q = useDebounced(search)
  const parcelId = Number(params.get('colis'))
  const data = useQuery({ queryKey: ['colis', 'chat', q], queryFn: () => list<Parcel>('/api/colis/', { q, limit: 30 }) })
  const selected = useQuery({ queryKey: ['colis', parcelId], queryFn: () => api<Parcel>('/api/colis/' + parcelId), enabled: parcelId > 0 })
  return <><PageHeader title="Assistant IA" description="Posez une question sur le suivi ou l’historique d’un colis."/>
    <div className="chat-layout"><aside className="panel chat-sidebar">
      <h2><MessageCircle size={18}/> Colis accessibles</h2><label><span className="sr-only">Rechercher un colis pour l’assistant</span><input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Rechercher un colis"/></label>
      {data.isPending && <Loading/>}{data.error && <ErrorBox error={data.error} retry={() => void data.refetch()}/>}
      <div className="chat-parcels">{data.data?.items.map((parcel) => <button key={parcel.id} className={parcelId === parcel.id ? 'active' : ''} onClick={() => setParams({ colis: String(parcel.id) })}>
        <Box size={17}/><span><strong>{parcel.NumeroSuivi}</strong><small>{parcel.Villedestination}</small></span></button>)}</div>
      {data.data?.items.length === 0 && <p className="muted">Aucun colis trouvé.</p>}
    </aside>
    {selected.data ? <Conversation key={parcelId} parcel={selected.data}/>
      : <section className="panel chat-empty">{parcelId && selected.isPending ? <Loading/> : selected.error ? <ErrorBox error={selected.error}/>
        : <Empty title="Sélectionnez un colis" detail="Choisissez un colis pour ouvrir la conversation."/>}</section>}
    </div>
  </>
}
