import { StrictMode, useState, type ReactNode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Link, Navigate, NavLink, Outlet, Route, Routes, useLocation } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Box, Building2, ChevronDown, ClipboardList, LayoutDashboard, LogOut, MapPinned, Menu, MessagesSquare, Truck, UserCircle, Users, X } from 'lucide-react'
import { AuthProvider, useAuth } from './auth'
import { roles, type Role } from './api'
import { Brand, ErrorBox, Loading } from './ui'
import { AccountPage, LoginPage, TrackingPage } from './session-pages'
import { DashboardPage, ParcelsPage } from './parcels'
import { ParcelDetail, ParcelForm } from './parcel-detail'
import { AccountsPage, ReferencesPage } from './references'
import { ChatPage } from './chat'
import './styles.css'

const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false, staleTime: 20_000 } } })

const nav = [
  { to: '/', label: 'Vue d’ensemble', icon: LayoutDashboard, manager: true },
  { to: '/colis', label: 'Colis', icon: Box },
  { to: '/livreurs', label: 'Livreurs', icon: Truck, manager: true },
  { to: '/zones', label: 'Zones', icon: MapPinned, manager: true },
  { to: '/expediteurs', label: 'Expéditeurs', icon: Building2, manager: true },
  { to: '/destinataires', label: 'Destinataires', icon: Users, client: true },
  { to: '/comptes', label: 'Comptes', icon: UserCircle, manager: true },
  { to: '/assistant', label: 'Assistant IA', icon: MessagesSquare },
]

function Protected() {
  const auth = useAuth()
  const location = useLocation()
  if (auth.loading) return <div className="center-screen"><Loading label="Vérification de la session…"/></div>
  if (auth.failure) return <div className="center-screen"><ErrorBox error={auth.failure} retry={auth.retry}/><button className="btn secondary" onClick={auth.logout}>Se déconnecter</button></div>
  if (!auth.user) return <Navigate to="/connexion" state={{ from: location.pathname }} replace/>
  return <Outlet/>
}

function Permit({ roles: allowed, children }: { roles: Role[]; children: ReactNode }) {
  const { user } = useAuth()
  return user && allowed.includes(user.role) ? children : <Navigate to="/colis" replace/>
}

function Shell() {
  const { user, logout } = useAuth()
  const [menu, setMenu] = useState(false)
  const [profile, setProfile] = useState(false)
  const location = useLocation()
  if (!user) return null
  const manager = user.role === 'gestionnaire'
  const available = nav.filter((item) => item.manager ? manager : item.client ? manager || user.role === 'client' : true)
  const current = available.find((item) => item.to !== '/' && location.pathname.startsWith(item.to))
  const title = current?.label ?? (location.pathname === '/profil' ? 'Mon compte' : 'Vue d’ensemble')
  return <div className="app-shell">
    {menu && <button className="sidebar-backdrop" aria-label="Fermer la navigation" onClick={() => setMenu(false)}/>}
    <aside className={'sidebar' + (menu ? ' open' : '')}>
      <Link className="sidebar-brand" to={manager ? '/' : '/colis'} onClick={() => setMenu(false)}><Brand/></Link>
      <button className="sidebar-close icon-button" aria-label="Fermer la navigation" onClick={() => setMenu(false)}><X size={19}/></button>
      <nav aria-label="Navigation principale">
        {available.map(({ to, label, icon: Icon }) => <NavLink key={to} to={to} end={to === '/'} onClick={() => setMenu(false)}>
          <Icon size={18} strokeWidth={1.8}/><span>{label}</span>
        </NavLink>)}
      </nav>
      <div className="sidebar-foot"><NavLink to="/profil" onClick={() => setMenu(false)}><UserCircle size={18}/>Mon compte</NavLink>
        <button onClick={logout}><LogOut size={18}/>Déconnexion</button></div>
    </aside>
    <div className="workspace">
      <header className="topbar">
        <div className="topbar-path"><button className="icon-button menu-button" aria-label="Ouvrir la navigation" onClick={() => setMenu(true)}><Menu size={21}/></button><ClipboardList size={17}/><span>{title}</span></div>
        <div className="profile-menu">
          <button className="profile-toggle" aria-expanded={profile} onClick={() => setProfile(!profile)}>
            <span className="avatar">{user.email.substring(0,2).toUpperCase()}</span>
            <span className="profile-text"><strong>{user.email}</strong><small>{roles[user.role]}</small></span><ChevronDown size={14}/>
          </button>
          {profile && <div className="profile-popover"><Link to="/profil" onClick={() => setProfile(false)}>Mon compte</Link><button onClick={logout}>Déconnexion</button></div>}
        </div>
      </header>
      <main className="workspace-main"><Outlet/></main>
    </div>
  </div>
}

function Home() {
  return useAuth().user?.role === 'gestionnaire' ? <DashboardPage/> : <Navigate to="/colis" replace/>
}

createRoot(document.getElementById('root')!).render(<StrictMode><QueryClientProvider client={queryClient}>
  <BrowserRouter><AuthProvider><Routes>
    <Route path="/connexion" element={<LoginPage/>}/>
    <Route path="/suivi" element={<TrackingPage/>}/>
    <Route element={<Protected/>}><Route element={<Shell/>}>
      <Route index element={<Home/>}/>
      <Route path="/colis" element={<ParcelsPage/>}/>
      <Route path="/colis/nouveau" element={<Permit roles={['gestionnaire', 'client']}><ParcelForm/></Permit>}/>
      <Route path="/colis/:id" element={<ParcelDetail/>}/>
      <Route path="/colis/:id/modifier" element={<Permit roles={['gestionnaire']}><ParcelForm edit/></Permit>}/>
      <Route path="/destinataires" element={<Permit roles={['gestionnaire','client']}><ReferencesPage kind="destinataires"/></Permit>}/>
      <Route path="/zones" element={<Permit roles={['gestionnaire']}><ReferencesPage kind="zones"/></Permit>}/>
      <Route path="/livreurs" element={<Permit roles={['gestionnaire']}><ReferencesPage kind="livreurs"/></Permit>}/>
      <Route path="/expediteurs" element={<Permit roles={['gestionnaire']}><ReferencesPage kind="clients"/></Permit>}/>
      <Route path="/comptes" element={<Permit roles={['gestionnaire']}><AccountsPage/></Permit>}/>
      <Route path="/assistant" element={<ChatPage/>}/>
      <Route path="/profil" element={<AccountPage/>}/>
      <Route path="*" element={<Navigate to="/" replace/>}/>
    </Route></Route>
  </Routes></AuthProvider></BrowserRouter>
</QueryClientProvider></StrictMode>)
