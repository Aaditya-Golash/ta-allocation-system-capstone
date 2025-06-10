import React from 'react';
import { Outlet } from 'react-router-dom';
import NavBar from '../../components/NavBar';

export default function CoordinatorLayout() {
  return (
    <div className="app-layout">
      <NavBar role="Coordinator" />
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}
