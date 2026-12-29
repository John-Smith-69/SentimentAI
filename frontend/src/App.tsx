import type { ReactNode } from 'react';
import { HashRouter, Navigate, Route, Routes } from 'react-router-dom';
import Layout from './layouts/Layout';
import { useHistory } from './hooks/useHistory';
import Home from './pages/Home';
import Dashboard from './pages/Dashboard';
import Analyze from './pages/Analyze';
import History from './pages/History';
import Stats from './pages/Stats';
import About from './pages/About';
export default function App() {
  const { items, loading, error, reload, remove, clear } = useHistory();
  const gate = (page: ReactNode) =>
    loading ? <p className="card muted">Chargement de l’historique…</p>
    : error ? <div className="card" role="alert"><p>{error}</p><button className="ghost" onClick={reload}>Réessayer</button></div>
    : page;
  return <HashRouter><Routes><Route element={<Layout />}>
    <Route path="/" element={<Home />} />
    <Route path="/dashboard" element={gate(<Dashboard items={items} />)} />
    <Route path="/analyze" element={<Analyze onSaved={reload} />} />
    <Route path="/history" element={gate(<History items={items} remove={remove} clear={clear} />)} />
    <Route path="/stats" element={gate(<Stats items={items} />)} />
    <Route path="/about" element={<About />} />
    <Route path="*" element={<Navigate to="/" />} />
  </Route></Routes></HashRouter>;
}
