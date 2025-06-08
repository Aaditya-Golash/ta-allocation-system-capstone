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
import { ScheduleProvider } from './context/ScheduleContext';
import StudentLayout from './pages/student/StudentLayout';
import StudentDashboard from './pages/student/Dashboard';
import CandidateHome from './pages/student/CandidateHome';
import Timetable from './pages/student/Timetable';
import Settings from './pages/student/Settings';
import PositionDetail from './pages/student/PositionDetail';
import AssignmentView from './pages/student/AssignmentView';
import InstructorLayout from './pages/instructor/InstructorLayout';
import InstructorDashboard from './pages/instructor/Dashboard';
import InstructorRequests from './pages/instructor/Requests';
import Review from './pages/instructor/Review';
import InstructorSettings from './pages/instructor/Settings';
import CoordinatorLayout from './pages/coordinator/CoordinatorLayout';
import CoordinatorDashboard from './pages/coordinator/Dashboard';
import CoordinatorAssign from './pages/coordinator/Assign';
import StudentProfile from './pages/coordinator/StudentProfile';
import IssueBoard from './pages/coordinator/IssueBoard';
import CoordinatorSettings from './pages/coordinator/Settings';
import AdminLayout from './pages/admin/AdminLayout';
import AdminDashboard from './pages/admin/Dashboard';
import AdminUsers from './pages/admin/Users';
import AdminCourses from './pages/admin/Courses';
import AdminApplications from './pages/admin/Applications';
import AdminRequests from './pages/admin/Requests';
import AdminAssignments from './pages/admin/Assignments';
import AdminReviews from './pages/admin/Reviews';

function ProtectedRoute({ allowedRoles }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" />;
  if (allowedRoles && !allowedRoles.includes(user.role)) return <Navigate to="/" />;
  return <Outlet />;
}

function App() {
  return (
    <AuthProvider>
      <ScheduleProvider>
        <Router>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/about" element={<About />} />
          <Route path="/help" element={<Help />} />
          <Route path="/faq" element={<FAQ />} />
          <Route path="/contact" element={<Contact />} />

          <Route element={<ProtectedRoute allowedRoles={["student"]} /> }>
            <Route path="/student" element={<StudentLayout />}>
              <Route path="dashboard" element={<StudentDashboard />} />
              <Route path="candidate-home" element={<CandidateHome />} />
              <Route path="timetable" element={<Timetable />} />
              <Route path="settings" element={<Settings />} />
              <Route path="position-detail/:id" element={<PositionDetail />} />
              <Route path="assignment-view/:id" element={<AssignmentView />} />
            </Route>
          </Route>
          <Route element={<ProtectedRoute allowedRoles={["instructor"]} /> }>
            <Route path="/instructor" element={<InstructorLayout />}>
              <Route path="dashboard" element={<InstructorDashboard />} />
              <Route path="requests" element={<InstructorRequests />} />
              <Route path="review/:studentId" element={<Review />} />
              <Route path="settings" element={<InstructorSettings />} />
            </Route>
          </Route>

          <Route element={<ProtectedRoute allowedRoles={["coordinator"]} /> }>
            <Route path="/coordinator" element={<CoordinatorLayout />}>
              <Route path="dashboard" element={<CoordinatorDashboard />} />
              <Route path="assign" element={<CoordinatorAssign />} />
              
              <Route path="student/:studentId" element={<StudentProfile />} />
              <Route path="issue-board" element={<IssueBoard />} />
              <Route path="settings" element={<CoordinatorSettings />} />
            </Route>
          </Route>

          <Route element={<ProtectedRoute allowedRoles={["admin"]} /> }>
            <Route path="/admin" element={<AdminLayout />}>
              <Route path="dashboard" element={<AdminDashboard />} />
              <Route path="users" element={<AdminUsers />} />
              <Route path="courses" element={<AdminCourses />} />
              <Route path="applications" element={<AdminApplications />} />
              <Route path="requests" element={<AdminRequests />} />
              <Route path="assignments" element={<AdminAssignments />} />
              <Route path="reviews" element={<AdminReviews />} />
            </Route>
          </Route>

        </Routes>
      </Router>
      </ScheduleProvider>
    </AuthProvider>
  );
}

export default App;
