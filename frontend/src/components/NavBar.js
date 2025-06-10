import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  LayoutGrid,
  User,
  Calendar,
  Settings,
  LogOut,
  Info,
  MessageSquare,
  HelpCircle,
  BookOpen
} from 'lucide-react';
import './NavBar.css';

const navConfig = {
  Student: [
    { title: 'Dashboard', icon: LayoutGrid, path: '/student/dashboard' },
    { title: 'Candidate Home', icon: User, path: '/student/candidate-home' },
    { title: 'Timetable', icon: Calendar, path: '/student/timetable' },
    { title: 'Settings', icon: Settings, path: '/student/settings' },
  ],
  Instructor: [
    { title: 'Dashboard', icon: LayoutGrid, path: '/instructor/dashboard' },
    { title: 'Requests', icon: User, path: '/instructor/requests' },
    { title: 'Settings', icon: Settings, path: '/instructor/settings' },
  ],
  Coordinator: [
    { title: 'Dashboard', icon: LayoutGrid, path: '/coordinator/dashboard' },
    { title: 'Assignments', icon: User, path: '/coordinator/assign' },
    { title: 'Issue Board', icon: HelpCircle, path: '/coordinator/issue-board' },
    { title: 'Settings', icon: Settings, path: '/coordinator/settings' },
  ],
  Admin: [
    { title: 'Dashboard', icon: LayoutGrid, path: '/admin/dashboard' },
    { title: 'User Accounts', icon: User, path: '/admin/users' },
    { title: 'Courses', icon: BookOpen, path: '/admin/courses' },
    { title: 'Applications', icon: Calendar, path: '/admin/applications' },
    { title: 'Requests', icon: MessageSquare, path: '/admin/requests' },
    { title: 'Assignments', icon: Calendar, path: '/admin/assignments' },
    { title: 'Reviews', icon: Info, path: '/admin/reviews' },
  ]
};

const NavBar = ({ role }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const navItems = navConfig[role] || [];

  const handleLogout = () => {
    // Add actual logout logic if needed
    navigate('/login');
  };

  const footerLinks = [
    { title: 'About us', icon: Info, path: '/about' },
    { title: 'Contact us', icon: MessageSquare, path: '/contact' },
    { title: 'Help center', icon: HelpCircle, path: '/help' },
    { title: 'FAQ', icon: BookOpen, path: '/faq' },
    { title: 'Logout', icon: LogOut, action: handleLogout },
  ];

  return (
    <aside className="navbar">
      <div className="navbar-header">
        <div className="navbar-logo">
          <img src="/ubc-logo-2018-crest-blue-rgb72.png" alt="UBC Logo" />
        </div>
        <span className="navbar-title">UBC {role} Portal</span>
      </div>

      <nav className="navbar-nav">
        {navItems.map((item) => (
          <button
            key={item.title}
            className={`nav-item ${location.pathname.startsWith(item.path) ? 'active' : ''}`}
            onClick={() => navigate(item.path)}
          >
            <item.icon className="nav-icon" />
            <span className="nav-title">{item.title}</span>
          </button>
        ))}
      </nav>

      <div className="navbar-footer">
        <hr className="separator" />
        <div className="footer-links">
          {footerLinks.map((item) => (
            <button
              key={item.title}
              className={`nav-item footer-item ${item.title === 'Logout' ? 'logout-item' : ''}`}
              onClick={item.action ? item.action : () => navigate(item.path)}
            >
              <item.icon className="nav-icon" />
              <span className="nav-title">{item.title}</span>
            </button>
          ))}
        </div>
      </div>
    </aside>
  );
};

export default NavBar;