import React from 'react';
import { Outlet, useNavigate } from 'react-router-dom';
import { Button } from '../../components/ui/button';
import Footer from '../../components/Footer';

export default function StudentLayout() {
  const navigate = useNavigate();

  const handleLogout = () => {
    // TODO: Implement logout logic
    navigate('/login');
  };

  return (
    <div className="flex flex-col min-h-screen">
      <header className="flex items-center justify-between px-6 py-4 bg-gray-100 shadow">
        <h2 className="text-xl font-semibold">Student Portal</h2>
        <Button variant="outline" onClick={handleLogout}>Logout</Button>
      </header>
      <div className="flex flex-1">
        <aside className="w-64 bg-gray-50 border-r p-6 space-y-4">
          <nav className="flex flex-col gap-4">
            <Button variant="ghost" onClick={() => navigate('/student/dashboard')}>Dashboard</Button>
            <Button variant="ghost" onClick={() => navigate('/student/candidate-home')}>Candidate Home</Button>
            <Button variant="ghost" onClick={() => navigate('/student/timetable')}>Timetable</Button>
            <Button variant="ghost" onClick={() => navigate('/student/settings')}>Settings</Button>
          </nav>
        </aside>
        <main className="flex-1 p-8 bg-white">
          <Outlet />
        </main>
      </div>
      <Footer />
    </div>
  );
} 