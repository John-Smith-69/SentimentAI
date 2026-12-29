import { useEffect, useState } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
const NAV = [['/', '🏠', 'Accueil'], ['/dashboard', '📊', 'Tableau de bord'], ['/analyze', '✨', 'Analyser'],
  ['/history', '🕘', 'Historique'], ['/stats', '📈', 'Statistiques'], ['/about', 'ℹ️', 'À propos']];

export default function Layout() {
  const [open, setOpen] = useState(() => window.innerWidth > 900);
  const [dark, setDark] = useState(() => matchMedia('(prefers-color-scheme: dark)').matches);
  const { pathname } = useLocation();
  useEffect(() => { document.documentElement.dataset.theme = dark ? 'dark' : 'light'; }, [dark]);
  useEffect(() => { if (window.innerWidth <= 900) setOpen(false); }, [pathname]);
  return (
    <div className={`app ${open ? 'open' : ''}`}>
      <aside>
        <strong className="logo">S<span>entimentAI</span></strong>
        <nav>{NAV.map(([to, icon, label]) => <NavLink key={to} to={to} end title={label}>{icon}<span>{label}</span></NavLink>)}</nav>
      </aside>
      <div className="main">
        <header>
          <button className="ghost" onClick={() => setOpen(!open)} aria-label="Afficher ou réduire le menu">☰</button>
          <strong>{NAV.find(n => n[0] === pathname)?.[2]}</strong>
          <button className="ghost" onClick={() => setDark(!dark)} aria-label="Changer de thème">{dark ? '☀️' : '🌙'}</button>
        </header>
        <main><Outlet /></main>
      </div>
    </div>
  );
}
