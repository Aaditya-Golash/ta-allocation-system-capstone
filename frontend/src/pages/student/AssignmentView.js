import React from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { useSchedule } from '../../context/ScheduleContext';

export default function AssignmentView() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { acceptTAAssignment } = useSchedule();
  const assignmentType = id === 'proctor' ? 'Proctor' : 'TA';
  
  const assignment = assignmentType === 'TA' ? {
    type: 'TA',
    course: 'Computer Science 101: Intro to Programming',
    meetingTime: 'Tuesdays and Thursdays 10:00-11:30 AM',
    location: 'Engineering Management Building, Room 1202',
    professor: {
      name: 'Dr. Sarah Price',
      email: 'sarah.price@ubc.ca',
      officeHours: 'Wednesdays 2:00-4:00 PM'
    },
    responsibilities: `As a Teaching Assistant for Computer Science 101, you will play a crucial role in supporting student learning and course delivery. Your primary responsibilities will include facilitating lab sessions where you'll guide students through hands-on programming exercises and help troubleshoot coding challenges. You'll be expected to grade assignments and provide constructive feedback to help students improve their programming skills.

Additionally, you'll hold regular office hours to provide one-on-one support to students who need extra help understanding course concepts. During these sessions, you'll answer questions about programming assignments, explain fundamental programming concepts, and help students debug their code. You may also be asked to assist with course administration tasks such as updating course materials and maintaining the online learning platform.

Collaboration with the instructor and other TAs is essential to ensure consistent grading standards and effective course delivery. You'll participate in weekly TA meetings to discuss course content, student progress, and any challenges that arise. This position offers an excellent opportunity to develop your teaching skills while reinforcing your own understanding of fundamental programming concepts.`,
    schedule: {
      Monday: [],
      Tuesday: [{ time: '10:00 AM', duration: '1.5 hours', type: 'Lecture Support' }],
      Wednesday: [{ time: '2:00 PM', duration: '2 hours', type: 'Office Hours' }],
      Thursday: [{ time: '10:00 AM', duration: '1.5 hours', type: 'Lecture Support' }],
      Friday: [{ time: '1:00 PM', duration: '3 hours', type: 'Lab Session' }],
      Saturday: [],
      Sunday: []
    },
    deadline: '2024-03-15'
  } : {
    type: 'Proctor',
    course: 'Computer Science 304: Intro to Databases',
    professor: {
      name: 'Dr. Aparna Lakshman',
      email: 'aparna.lakshman@ubc.ca',
      officeHours: 'Fridays 1:00-3:00 PM'
    },
    examDetails: {
      date: 'April 15, 2024',
      time: '9:00 AM - 12:00 PM',
      location: 'Engineering Management Building, Room 1202',
      duration: '3 hours',
      studentsCount: '45 students'
    },
    responsibilities: `As a Proctor for the Computer Science 304 final examination, you will be responsible for ensuring the integrity and smooth operation of the exam process. Your primary duties include arriving at the examination venue 30 minutes before the scheduled start time to assist with setup and preparation.

During the examination, you will distribute exam papers to students, ensure they have all necessary materials, and monitor the examination room to maintain academic integrity. You must be vigilant in observing student behavior while being respectful of their need to concentrate. Any suspected academic misconduct should be reported immediately to the supervising instructor.

You will also be responsible for answering procedural questions from students, managing time announcements, and collecting completed examinations at the end of the session. Clear communication and professional demeanor are essential throughout the examination period.`,
    duties: [
      'Arrive 30 minutes before exam start time',
      'Assist with room setup and preparation',
      'Distribute exam papers and materials to students',
      'Monitor students during the examination period',
      'Ensure academic integrity is maintained',
      'Answer procedural questions from students',
      'Make time announcements as needed',
      'Collect completed exams at the end of the session'
    ],
    deadline: '2024-03-10'
  };

  const handleAccept = () => {
    
    acceptTAAssignment({
      id: `assignment-${Date.now()}`, 
      type: assignment.type,
      course: assignment.course,
      professor: assignment.professor.name,
      schedule: assignment.schedule || assignment.examDetails
    });
    
    alert('Position accepted! You will receive further instructions via email. Your schedule has been updated.');
    navigate('/student/candidate-home');
  };

  const handleDecline = () => {
    alert('Position declined. The coordinator has been notified.');
    navigate('/student/candidate-home');
  };

  const timeSlots = [
    '8:00 AM', '9:00 AM', '10:00 AM', '11:00 AM', '12:00 PM',
    '1:00 PM', '2:00 PM', '3:00 PM', '4:00 PM', '5:00 PM', '6:00 PM'
  ];

  const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

  const getScheduleForTimeSlot = (day, timeSlot) => {
    const daySchedule = assignment.schedule[day] || [];
    return daySchedule.find(item => item.time === timeSlot);
  };

  return (
    <div className="max-w-4xl mx-auto bg-white min-h-screen">
     
      <div className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center gap-4 mb-4">
          <Link 
            to="/student/candidate-home" 
            className="text-blue-600 hover:text-blue-800 font-medium"
          >
            ← Back to Candidate Home
          </Link>
        </div>
        
        <div className="flex items-center gap-4 mb-4">
          <div className="w-16 h-16 bg-blue-100 rounded-lg flex items-center justify-center">
            <span className="text-blue-600 font-bold text-lg">UBC</span>
          </div>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              {assignment.type === 'TA' ? 'TA for' : 'Proctor for'} {assignment.course}
            </h1>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
          {assignment.type === 'TA' ? (
            <div>
              <h3 className="font-semibold text-gray-900 mb-2">Meeting Time and Location</h3>
              <div className="text-gray-700 space-y-1">
                <div><strong>Time:</strong> {assignment.meetingTime}</div>
                <div><strong>Location:</strong> {assignment.location}</div>
              </div>
            </div>
          ) : (
            <div>
              <h3 className="font-semibold text-gray-900 mb-2">Exam Details</h3>
              <div className="text-gray-700 space-y-1">
                <div><strong>Date:</strong> {assignment.examDetails.date}</div>
                <div><strong>Time:</strong> {assignment.examDetails.time}</div>
                <div><strong>Location:</strong> {assignment.examDetails.location}</div>
                <div><strong>Duration:</strong> {assignment.examDetails.duration}</div>
                <div><strong>Students:</strong> {assignment.examDetails.studentsCount}</div>
              </div>
            </div>
          )}
          
          <div>
            <h3 className="font-semibold text-gray-900 mb-2">Professor</h3>
            <div className="text-gray-700 space-y-1">
              <div><strong>Name:</strong> {assignment.professor.name}</div>
              <div><strong>Email:</strong> {assignment.professor.email}</div>
              <div><strong>Office Hours:</strong> {assignment.professor.officeHours}</div>
            </div>
          </div>
        </div>
      </div>

 
      <div className="px-6 py-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Responsibilities</h2>
        <div className="bg-gray-50 rounded-lg p-6 mb-8">
          <div className="text-gray-700 leading-relaxed whitespace-pre-line">
            {assignment.responsibilities}
          </div>
        </div>

        {assignment.type === 'TA' ? (
          <>
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Weekly Schedule</h2>
            <div className="bg-white border border-gray-200 rounded-lg overflow-hidden mb-8">
              <div className="overflow-x-auto">
                <table className="w-full min-w-full">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-3 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider w-20">
                        Time
                      </th>
                      {days.map(day => (
                        <th key={day} className="px-3 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                          {day}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {timeSlots.map(timeSlot => (
                      <tr key={timeSlot} className="hover:bg-gray-50">
                        <td className="px-3 py-4 text-sm font-medium text-gray-900 bg-gray-50">
                          {timeSlot}
                        </td>
                        {days.map(day => {
                          const scheduleItem = getScheduleForTimeSlot(day, timeSlot);
                          return (
                            <td key={`${day}-${timeSlot}`} className="px-3 py-4 text-center">
                              {scheduleItem ? (
                                <div className="bg-blue-600 text-white px-2 py-1 rounded text-xs font-medium">
                                  {scheduleItem.type}
                                </div>
                              ) : (
                                <div className="h-6"></div>
                              )}
                            </td>
                          );
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        ) : (
          <>
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Proctor Duties</h2>
            <div className="bg-white border border-gray-200 rounded-lg p-6 mb-8">
              <ul className="space-y-3">
                {assignment.duties.map((duty, index) => (
                  <li key={index} className="flex items-start">
                    <div className="flex-shrink-0 w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-sm font-medium mr-3 mt-0.5">
                      {index + 1}
                    </div>
                    <span className="text-gray-700">{duty}</span>
                  </li>
                ))}
              </ul>
            </div>
            
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Exam Schedule</h2>
            <div className="bg-white border border-gray-200 rounded-lg overflow-hidden mb-8">
              <div className="bg-gray-50 px-6 py-4 border-b border-gray-200">
                <h3 className="text-lg font-medium text-gray-900">Final Examination</h3>
              </div>
              <div className="p-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="space-y-4">
                    <div className="flex justify-between">
                      <span className="font-medium text-gray-900">Date:</span>
                      <span className="text-gray-700">{assignment.examDetails.date}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="font-medium text-gray-900">Time:</span>
                      <span className="text-gray-700">{assignment.examDetails.time}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="font-medium text-gray-900">Duration:</span>
                      <span className="text-gray-700">{assignment.examDetails.duration}</span>
                    </div>
                  </div>
                  <div className="space-y-4">
                    <div className="flex justify-between">
                      <span className="font-medium text-gray-900">Location:</span>
                      <span className="text-gray-700">{assignment.examDetails.location}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="font-medium text-gray-900">Students:</span>
                      <span className="text-gray-700">{assignment.examDetails.studentsCount}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="font-medium text-gray-900">Arrival Time:</span>
                      <span className="text-gray-700 font-medium text-red-600">8:30 AM (30 min early)</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </>
        )}

        <div className="flex justify-center gap-4 pt-6 border-t border-gray-200">
          {assignment.type === 'TA' ? (
            <>
              <button
                onClick={handleDecline}
                className="px-8 py-3 bg-white border-2 border-red-600 text-red-600 rounded-lg hover:bg-red-50 transition-colors duration-200 font-medium"
              >
                Decline
              </button>
              <button
                onClick={handleAccept}
                className="px-8 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors duration-200 font-medium"
              >
                Accept
              </button>
            </>
          ) : (
            <button
              onClick={() => {
                alert('Proctor assignment acknowledged. You will receive further instructions via email.');
                navigate('/student/candidate-home');
              }}
              className="px-8 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors duration-200 font-medium"
            >
              Acknowledge
            </button>
          )}
        </div>
      </div>
    </div>
  );
} 