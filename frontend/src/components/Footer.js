import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Info, MessageSquare, HelpCircle, BookOpen } from 'lucide-react';

export default function Footer() {
  const navigate = useNavigate();
  return (
    <nav className="w-full py-4 bg-gradient-to-t from-gray-100 to-transparent flex justify-center gap-12 border-t">
      <button className="flex flex-col items-center focus:outline-none" onClick={() => navigate('/about')}>
        <Info className="w-7 h-7 mb-1" />
        <span className="text-xs">About us</span>
      </button>
      <button className="flex flex-col items-center focus:outline-none" onClick={() => navigate('/contact')}>
        <MessageSquare className="w-7 h-7 mb-1" />
        <span className="text-xs">Contact us</span>
      </button>
      <button className="flex flex-col items-center focus:outline-none" onClick={() => navigate('/help')}>
        <HelpCircle className="w-7 h-7 mb-1" />
        <span className="text-xs">Help center</span>
      </button>
      <button className="flex flex-col items-center focus:outline-none" onClick={() => navigate('/faq')}>
        <BookOpen className="w-7 h-7 mb-1" />
        <span className="text-xs">FAQ</span>
      </button>
    </nav>
  );
} 