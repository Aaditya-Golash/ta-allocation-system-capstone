
import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, Outlet } from 'react-router-dom';
import Home from './pages/Home';
import Login from './pages/Login';
import Register from './pages/Register';
import { AuthProvider, useAuth } from './context/AuthContext';
import StudentLayout from './pages/student/StudentLayout';
import InstructorLayout from './pages/instructor/InstructorLayout';
import InstructorDashboard from './pages/instructor/Dashboard';
import InstructorRequests from './pages/instructor/Requests';
import Review from './pages/instructor/Review';
import InstructorSettings from './pages/instructor/Settings';
import CoordinatorLayout from './pages/coordinator/CoordinatorLayout';
import AdminLayout from './pages/admin/AdminLayout';

function ProtectedRoute({ allowedRoles }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" />;
  if (allowedRoles && !allowedRoles.includes(user.role)) return <Navigate to="/" />;
  return <Outlet />;
}

function App() {
  return (
    <AuthProvider>
        <Router>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
         

          <Route 
            path="/student/*" 
            element={
              <ProtectedRoute allowedRoles={["student"]}>
                <StudentLayout />
              </ProtectedRoute>
            } 
          />
          <Route element={<ProtectedRoute allowedRoles={["instructor"]} />}>
            <Route path="/instructor" element={<InstructorLayout />}>
              <Route path="dashboard" element={<InstructorDashboard />} />
              <Route path="requests" element={<InstructorRequests />} />
              <Route path="review/:studentId" element={<Review />} />
              <Route path="settings" element={<InstructorSettings />} />
            </Route>
          </Route>
          <Route 
            path="/coordinator/*" 
            element={
              <ProtectedRoute allowedRoles={["coordinator"]}>
                <CoordinatorLayout />
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/admin/*" 
            element={
              <ProtectedRoute allowedRoles={["admin"]}>
                <AdminLayout />
              </ProtectedRoute>
            } 
          />

        </Routes>
      </Router>
    </AuthProvider>

import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom"; // Import routing system
import PageNotFound from "./pages/PageNotFound"; // Our custom 404 page
import "./App.css"; // App-wide styles

function App() {
  return (
    // Router wraps our whole app and enables navigation between pages
    <Router>
      <Routes>
        {/* This is the default home route (landing page) */}
        <Route path="/" element={
          <div className="App">
            <header className="App-header">
              <h1>Welcome to the TA Management System</h1>
              <p>Edit <code>App.js</code> to customize this landing page.</p>
            </header>
          </div>
        } />

        {/* This wildcard route catches all unknown URLs and shows the 404 page */}
        <Route path="*" element={<PageNotFound />} />
      </Routes> 
    </Router>

  );
}

export default App;
