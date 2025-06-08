import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Modal from '../../components/ui/Modal';
import { useSchedule } from '../../context/ScheduleContext';

export default function CandidateHome() {
  const navigate = useNavigate();
  const [modalOpen, setModalOpen] = useState(false);
  const [selectedTask, setSelectedTask] = useState(null);
  const { acceptedAssignments, removeTAAssignment } = useSchedule();
  
  const applications = [
    { 
      course: 'Computer Science 304: Intro to Databases', 
      instructor: 'Aparna Lakshman', 
      dateSubmitted: '18-02-2024', 
      status: 'Under Review' 
    },
    { 
      course: 'Computer Science 121: Intro to Programming', 
      instructor: 'Sarah Price', 
      dateSubmitted: '18-02-2024', 
      status: 'Assigned' 
    },
    { 
      course: 'Computer Science 222: Data Structures', 
      instructor: 'Yves Lucet', 
      dateSubmitted: '18-02-2024', 
      status: 'Not Longer under Consideration' 
    },
  ];

  const tasks = [
    {
      type: 'TA',
      title: 'You have been assigned a TA position!',
      message: 'You have been assigned to TA Computer Science 121: Intro to Programming for Sarah Price. This is a great opportunity to develop your teaching skills.',
      course: 'Computer Science 121: Intro to Programming',
      instructor: 'Sarah Price',
      duties: ['Hold weekly office hours', 'Grade assignments and exams', 'Assist with lab sessions', 'Answer student questions on discussion forums'],
      schedule: 'Tuesdays and Thursdays, 2:00 PM - 4:00 PM',
      deadline: '2024-03-15'
    },
    {
      type: 'Proctor',
      title: 'You have been assigned a proctor assignment',
      message: 'You have been assigned to proctor a final examination for Computer Science 304: Intro to Databases.',
      course: 'Computer Science 304: Intro to Databases',
      instructor: 'Aparna Lakshman',
      examDetails: {
        date: 'April 15, 2024',
        time: '9:00 AM - 12:00 PM',
        location: 'Engineering Management Building, Room 1202',
        duration: '3 hours',
        studentsCount: '45 students'
      },
      duties: ['Arrive 30 minutes before exam start', 'Distribute exam papers', 'Monitor students during exam', 'Collect completed exams'],
      deadline: '2024-03-10'
    },
  ];

  const suggestedPositions = [
    { 
      course: 'Computer Science 310: Advanced Databases', 
      description: 'Based on your application to Computer Science 304', 
      faculty: 'Computer Science Department',
      instructor: 'Dr. Michael Chen',
      requirements: 'Previous database experience preferred'
    },
    { 
      course: 'Computer Science 225: Advanced Programming', 
      description: 'Based on your application to Computer Science 121', 
      faculty: 'Computer Science Department',
      instructor: 'Dr. Jennifer Walsh',
      requirements: 'Strong programming background required'
    },
  ];

  const handleViewAssignment = (task) => {
   
    navigate(`/student/assignment-view/${task.type === 'TA' ? 'ta' : 'proctor'}`);
  };

  const handleAccept = () => {
    setModalOpen(false);
    alert(`Position accepted! You will receive further instructions via email.`);
  };

  const handleDecline = () => {
    setModalOpen(false);
    alert('Position declined. The coordinator has been notified.');
  };

  const handleDeclineAccepted = (assignment) => {
    const confirmDecline = window.confirm(
      `Are you sure you want to decline your ${assignment.type} position for ${assignment.course}? This will remove the schedule from your timetable and notify the coordinator.`
    );
    
    if (confirmDecline) {
      removeTAAssignment(assignment.id);
      alert('Position declined successfully. Your schedule has been updated and the coordinator has been notified.');
    }
  };

  const getStatusColor = (status) => {
    switch(status) {
      case 'Assigned': return 'text-green-600 bg-green-50';
      case 'Under Review': return 'text-blue-600 bg-blue-50';
      case 'Not Longer under Consideration': return 'text-red-600 bg-red-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  return (
    <div className="max-w-7xl mx-auto space-y-8">
    
      <div className="bg-white rounded-lg shadow-sm border p-6">
        <h1 className="text-2xl font-bold text-gray-900">Welcome, Candidate</h1>
        <p className="text-gray-600 mt-2">Here's an overview of your applications and assignments</p>
      </div>

      
      <section className="bg-white rounded-lg shadow-sm border">
        <div className="p-6 border-b border-gray-200">
          <h2 className="text-xl font-semibold text-gray-900">My Applications</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Course</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Instructor</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Date Submitted</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {applications.map((app, i) => (
                <tr key={i} className="hover:bg-gray-50">
                  <td className="px-6 py-4">
                    <div className="text-sm font-medium text-gray-900">{app.course}</div>
                  </td>
                  <td className="px-6 py-4">
                    <div className="text-sm text-gray-900">{app.instructor}</div>
                  </td>
                  <td className="px-6 py-4">
                    <div className="text-sm text-gray-900">{app.dateSubmitted}</div>
                  </td>
                  <td className="px-6 py-4">
                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getStatusColor(app.status)}`}>
                      {app.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

     
      {acceptedAssignments.length > 0 && (
        <section className="bg-white rounded-lg shadow-sm border">
          <div className="p-6 border-b border-gray-200">
            <h2 className="text-xl font-semibold text-gray-900">Accepted Assignments</h2>
            <p className="text-sm text-gray-600 mt-1">Your current TA positions - click decline to withdraw</p>
          </div>
          <div className="divide-y divide-gray-200">
            {acceptedAssignments.map((assignment, i) => (
              <div key={i} className="p-6 flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <div className="px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                      {assignment.type} Position
                    </div>
                    <div className="text-xs text-green-600 font-medium">
                      ✓ Accepted
                    </div>
                  </div>
                  <div className="font-semibold text-lg text-gray-900 mb-1">{assignment.course}</div>
                  <div className="text-gray-600 text-sm mb-2">Professor: {assignment.professor}</div>
                  <div className="text-sm text-gray-500">
                    Schedule has been added to your timetable
                  </div>
                </div>
                <button 
                  className="ml-6 px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 transition-colors duration-200 font-medium"
                  onClick={() => handleDeclineAccepted(assignment)}
                >
                  Decline Position
                </button>
              </div>
            ))}
          </div>
        </section>
      )}
   
      <section className="bg-white rounded-lg shadow-sm border">
        <div className="p-6 border-b border-gray-200">
          <h2 className="text-xl font-semibold text-gray-900">My Tasks</h2>
        </div>
        <div className="divide-y divide-gray-200">
          {tasks.map((task, i) => (
            <div key={i} className="p-6 flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center gap-3 mb-2">
                  <div className={`px-2 py-1 rounded-full text-xs font-medium ${
                    task.type === 'TA' ? 'bg-blue-100 text-blue-800' : 'bg-purple-100 text-purple-800'
                  }`}>
                    {task.type === 'TA' ? 'TA Assignment' : 'Proctor Assignment'}
                  </div>
                  {task.deadline && (
                    <div className="text-xs text-gray-500">
                      Respond by: {task.deadline}
                    </div>
                  )}
                </div>
                <div className="font-semibold text-lg text-gray-900 mb-1">{task.title}</div>
                <div className="text-gray-600 text-sm mb-2">{task.message}</div>
                <div className="text-sm text-gray-500">
                  <span className="font-medium">Course:</span> {task.course}
                </div>
              </div>
              <button 
                className="ml-6 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors duration-200 font-medium"
                onClick={() => handleViewAssignment(task)}
              >
                View Assignment
              </button>
            </div>
          ))}
        </div>
      </section>

   
      <section className="bg-white rounded-lg shadow-sm border">
        <div className="p-6 border-b border-gray-200">
          <h2 className="text-xl font-semibold text-gray-900">Suggested Positions</h2>
          <p className="text-sm text-gray-600 mt-1">Positions you might be interested in based on your applications</p>
        </div>
        <div className="p-6 space-y-4">
          {suggestedPositions.map((pos, i) => (
            <div key={i} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow duration-200">
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <div className="font-semibold text-gray-900 mb-1">{pos.course}</div>
                  <div className="text-sm text-gray-600 mb-2">{pos.description}</div>
                  <div className="text-sm text-gray-500 space-y-1">
                    <div><span className="font-medium">Instructor:</span> {pos.instructor}</div>
                    <div><span className="font-medium">Department:</span> {pos.faculty}</div>
                    <div><span className="font-medium">Requirements:</span> {pos.requirements}</div>
                  </div>
                </div>
                <button className="ml-4 px-4 py-2 bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200 transition-colors duration-200 font-medium">
                  View Position
                </button>
              </div>
            </div>
          ))}
        </div>
      </section>

     
      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title={selectedTask?.title}>
        <div className="space-y-4">
          <div className="text-gray-700">{selectedTask?.message}</div>
          
          <div className="bg-gray-50 rounded-lg p-4 space-y-3">
            <div><span className="font-semibold">Course:</span> {selectedTask?.course}</div>
            <div><span className="font-semibold">Instructor:</span> {selectedTask?.instructor}</div>
            
            {selectedTask?.type === 'TA' && (
              <>
                <div><span className="font-semibold">Schedule:</span> {selectedTask?.schedule}</div>
                <div>
                  <span className="font-semibold">Responsibilities:</span>
                  <ul className="list-disc list-inside ml-4 mt-1 space-y-1">
                    {selectedTask?.duties?.map((duty, index) => (
                      <li key={index} className="text-sm">{duty}</li>
                    ))}
                  </ul>
                </div>
              </>
            )}
            
            {selectedTask?.type === 'Proctor' && selectedTask?.examDetails && (
              <>
                <div><span className="font-semibold">Exam Date:</span> {selectedTask.examDetails.date}</div>
                <div><span className="font-semibold">Time:</span> {selectedTask.examDetails.time}</div>
                <div><span className="font-semibold">Location:</span> {selectedTask.examDetails.location}</div>
                <div><span className="font-semibold">Duration:</span> {selectedTask.examDetails.duration}</div>
                <div><span className="font-semibold">Students:</span> {selectedTask.examDetails.studentsCount}</div>
                <div>
                  <span className="font-semibold">Duties:</span>
                  <ul className="list-disc list-inside ml-4 mt-1 space-y-1">
                    {selectedTask?.duties?.map((duty, index) => (
                      <li key={index} className="text-sm">{duty}</li>
                    ))}
                  </ul>
                </div>
              </>
            )}
            
            {selectedTask?.deadline && (
              <div className="bg-yellow-50 border border-yellow-200 rounded p-3">
                <span className="font-semibold text-yellow-800">Please respond by:</span> 
                <span className="text-yellow-800"> {selectedTask.deadline}</span>
              </div>
            )}
          </div>
          
          {selectedTask?.type === 'TA' && (
            <div className="flex gap-3 justify-end pt-4">
              <button 
                className="px-6 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 transition-colors duration-200 font-medium" 
                onClick={handleDecline}
              >
                Decline
              </button>
              <button 
                className="px-6 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 transition-colors duration-200 font-medium" 
                onClick={handleAccept}
              >
                Accept
              </button>
            </div>
          )}
          
          {selectedTask?.type === 'Proctor' && (
            <div className="flex justify-end pt-4">
              <button 
                className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors duration-200 font-medium" 
                onClick={() => setModalOpen(false)}
              >
                Acknowledge
              </button>
            </div>
          )}
        </div>
      </Modal>
    </div>
  );
} 