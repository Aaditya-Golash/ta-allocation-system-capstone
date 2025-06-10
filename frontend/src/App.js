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
  );
}

export default App;
