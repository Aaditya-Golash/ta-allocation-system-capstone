import React from 'react';
import { Outlet } from 'react-router-dom';
import NavBar from '../../components/NavBar';

export default function InstructorLayout() {
  return (
    <div className="app-layout">
      <NavBar role="Instructor" />
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}