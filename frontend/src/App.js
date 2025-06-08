import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, Outlet } from 'react-router-dom';
import Home from './pages/Home';
import Login from './pages/Login';
import Register from './pages/Register';
import About from './pages/About';
import Help from './pages/Help';
import FAQ from './pages/FAQ';
import Contact from './pages/Contact';
import { AuthProvider, useAuth } from './context/AuthContext';
// Student
import StudentLayout from './pages/student/StudentLayout';
import StudentDashboard from './pages/student/Dashboard';
import StudentApplications from './pages/student/Applications';
import StudentPositions from './pages/student/Positions';
import StudentProfile from './pages/student/Profile';
import CandidateHome from './pages/student/CandidateHome';
import Timetable from './pages/student/Timetable';
import Settings from './pages/student/Settings';
import PositionDetail from './pages/student/PositionDetail';
// Instructor
import InstructorLayout from './pages/instructor/InstructorLayout';
import InstructorDashboard from './pages/instructor/Dashboard';
import InstructorRequests from './pages/instructor/Requests';
import Review from './pages/instructor/Review';
import InstructorSettings from './pages/instructor/Settings';
// Coordinator
import CoordinatorLayout from './pages/coordinator/CoordinatorLayout';
import CoordinatorDashboard from './pages/coordinator/Dashboard';
import CoordinatorAssign from './pages/coordinator/Assign';
import CoordinatorRequests from './pages/coordinator/Requests';
import CoordinatorStudents from './pages/coordinator/Students';
// Admin
import AdminLayout from './pages/admin/AdminLayout';
import AdminDashboard from './pages/admin/Dashboard';
import AdminUsers from './pages/admin/Users';
import AdminCourses from './pages/admin/Courses';
import AdminSettings from './pages/admin/Settings';
import AdminWindow from './pages/admin/Window';
// TODO: Import other role layouts/pages as you scaffold them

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
          <Route path="/about" element={<About />} />
          <Route path="/help" element={<Help />} />
          <Route path="/faq" element={<FAQ />} />
          <Route path="/contact" element={<Contact />} />

          {/* Student Portal */}
          <Route element={<ProtectedRoute allowedRoles={["student"]} /> }>
            <Route path="/student" element={<StudentLayout />}>
              <Route path="dashboard" element={<StudentDashboard />} />
              <Route path="applications" element={<StudentApplications />} />
              <Route path="positions" element={<StudentPositions />} />
              <Route path="profile" element={<StudentProfile />} />
              <Route path="candidate-home" element={<CandidateHome />} />
              <Route path="timetable" element={<Timetable />} />
              <Route path="settings" element={<Settings />} />
              <Route path="position-detail/:id" element={<PositionDetail />} />
            </Route>
          </Route>

          {/* Instructor Portal */}
          <Route element={<ProtectedRoute allowedRoles={["instructor"]} /> }>
            <Route path="/instructor" element={<InstructorLayout />}>
              <Route path="dashboard" element={<InstructorDashboard />} />
              <Route path="requests" element={<InstructorRequests />} />
              <Route path="review/:studentId" element={<Review />} />
              <Route path="settings" element={<InstructorSettings />} />
            </Route>
          </Route>

          {/* Coordinator Portal */}
          <Route element={<ProtectedRoute allowedRoles={["coordinator"]} /> }>
            <Route path="/coordinator" element={<CoordinatorLayout />}>
              <Route path="dashboard" element={<CoordinatorDashboard />} />
              <Route path="assign" element={<CoordinatorAssign />} />
              <Route path="requests" element={<CoordinatorRequests />} />
              <Route path="students" element={<CoordinatorStudents />} />
            </Route>
          </Route>

          {/* Admin Portal */}
          <Route element={<ProtectedRoute allowedRoles={["admin"]} /> }>
            <Route path="/admin" element={<AdminLayout />}>
              <Route path="dashboard" element={<AdminDashboard />} />
              <Route path="users" element={<AdminUsers />} />
              <Route path="courses" element={<AdminCourses />} />
              <Route path="settings" element={<AdminSettings />} />
              <Route path="window" element={<AdminWindow />} />
            </Route>
          </Route>

          {/* TODO: Add Coordinator, Admin portals */}
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;
