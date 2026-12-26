import { useState, type FormEvent } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { ArrowRight, Eye, EyeOff, MapPin, PackageSearch, ShieldCheck } from 'lucide-react'
import { Link, Navigate, useLocation } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import { api, dateLabel, publicTracking, roles, type Tracking } from './api'
import { useAuth } from './auth'
import { BackLink, Badge, Brand, ErrorBox, Loading, PageHeader, Timeline } from './ui'

const loginSchema = z.object({ email: z.email('Saisissez une adresse e-mail valide.'), password: z.string().min(1, 'Saisissez votre mot de passe.') })

export function LoginPage() {
  const { user, login, loading, expired, failure, retry } = useAuth()
  const location = useLocation()
  const [visible, setVisible] = useState(false)
  const { register, handleSubmit, formState: { errors } } = useForm({ resolver: zodResolver(loginSchema) })
  const submit = useMutation({ mutationFn: (values: z.infer<typeof loginSchema>) => login(values.email, values.password) })
  if (user) return <Navigate to={location.state?.from || '/'} replace/>
  return <div className="login-layout">
    <section className="login-cover"><div className="login-cover-content">
      <Brand/>
      <div><span className="login-location"><MapPin size={16}/> Maroc</span><h1>Le suivi des livraisons au Maroc</h1></div>
    </div></section>
    <main className="login-main">
      <div className="login-mobile-brand"><Brand/></div>
      <div className="login-card">
        <span className="login-symbol"><ShieldCheck size={25}/></span>
        <h2>Connexion</h2><p>Accédez à votre espace SmartLogi.</p>
        {expired && <div className="notice" role="status">Votre session a expiré. Reconnectez-vous pour continuer.</div>}
        {failure && <ErrorBox error={failure} retry={retry}/>}
        {submit.error && <ErrorBox error={submit.error}/>}
        <form className="form-stack" onSubmit={handleSubmit((values) => submit.mutate(values))} noValidate>
          <label>Adresse e-mail<input type="email" autoComplete="username" placeholder="vous@entreprise.ma" {...register('email')}/>{errors.email && <small className="field-error">{errors.email.message}</small>}</label>
          <label>Mot de passe<span className="password-input"><input type={visible ? 'text' : 'password'} autoComplete="current-password" {...register('password')}/>
            <button type="button" className="icon-button" onClick={() => setVisible(!visible)} aria-label={visible ? 'Masquer le mot de passe' : 'Afficher le mot de passe'}>{visible ? <EyeOff size={18}/> : <Eye size={18}/>}</button></span>
            {errors.password && <small className="field-error">{errors.password.message}</small>}</label>
          <button className="btn primary" disabled={submit.isPending || loading}>{submit.isPending || loading ? 'Connexion…' : 'Se connecter'}<ArrowRight size={17}/></button>
        </form>
        {publicTracking && <Link className="inline-link login-track" to="/suivi"><PackageSearch size={18}/>Suivre un colis</Link>}
      </div>
    </main>
  </div>
}

export function AccountPage() {
  const { user, logout } = useAuth()
  if (!user) return null
  return <><PageHeader title="Mon compte" description="Informations de votre compte SmartLogi."/>
    <section className="panel account-panel"><div className="account-heading"><span className="avatar large">{user.email.slice(0,2).toUpperCase()}</span><div><h2>{user.email}</h2><span>{roles[user.role]}</span></div></div>
      <dl className="detail-grid"><div><dt>Adresse e-mail</dt><dd>{user.email}</dd></div>
        <div><dt>Rôle</dt><dd>{roles[user.role]}</dd></div><div><dt>Compte créé le</dt><dd>{dateLabel(user.created_at)}</dd></div>
        {user.client_expediteur_id !== null && <div><dt>Profil expéditeur</dt><dd>#{user.client_expediteur_id}</dd></div>}
        {user.livreur_id !== null && <div><dt>Profil livreur</dt><dd>#{user.livreur_id}</dd></div>}</dl>
      <button className="btn secondary" onClick={logout}>Se déconnecter</button></section>
  </>
}

export function TrackingPage() {
  const [number, setNumber] = useState('')
  const tracking = useMutation({ mutationFn: (value: string) => api<Tracking>('/api/suivi/' + encodeURIComponent(value), undefined, true) })
  if (!publicTracking) return <Navigate to="/connexion" replace/>
  const submit = (event: FormEvent) => { event.preventDefault(); if (number.trim()) tracking.mutate(number.trim()) }
  return <main className="tracking-layout"><Brand/><BackLink to="/connexion">Connexion</BackLink>
    <PageHeader title="Suivre un colis" description="Consultez les étapes de livraison avec votre numéro de suivi."/>
    <form className="panel tracking-form" onSubmit={submit}><label>Numéro de suivi<input required value={number} onChange={(e) => setNumber(e.target.value)} placeholder="SL-…" maxLength={100}/></label><button className="btn primary" disabled={tracking.isPending}>Rechercher</button></form>
    {tracking.isPending && <Loading/>}{tracking.error && <ErrorBox error={tracking.error}/>}
    {tracking.data && <section className="panel tracking-result"><div className="panel-heading"><h2>{tracking.data.numero_suivi}</h2><Badge status={tracking.data.statut}/></div><Timeline events={tracking.data.historique}/></section>}
  </main>
}
