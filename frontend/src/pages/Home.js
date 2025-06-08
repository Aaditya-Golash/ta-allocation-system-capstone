import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import Footer from '../components/Footer';

export default function Home() {
  const navigate = useNavigate();
  return (
    <div className="flex flex-col min-h-screen justify-between bg-white">
      {/* Header */}
      <header className="w-full py-4 shadow-sm bg-gray-50">
        <h1 className="text-2xl font-semibold text-center">TA Allocation system</h1>
      </header>
      {/* Main Content */}
      <main className="flex flex-1 flex-col items-center justify-center">
        <img
          src="https://upload.wikimedia.org/wikipedia/commons/thumb/8/8a/UBC_logo_crest.png/320px-UBC_logo_crest.png"
          alt="UBC Logo"
          className="w-32 h-32 mb-6"
        />
        <div className="mb-8 text-center">
          <h2 className="text-lg font-medium mb-2">Streamlining TA assignments for UBCO</h2>
        </div>
        <div className="flex gap-8 mb-8">
          <Button variant="outline" onClick={() => navigate('/login')}>LOG IN</Button>
          <Button variant="outline" onClick={() => navigate('/register')}>SIGN UP</Button>
        </div>
      </main>
      <Footer />
    </div>
  );
} 