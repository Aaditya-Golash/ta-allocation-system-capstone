import React from 'react';
import { useNavigate } from 'react-router-dom';

export default function InstructorDashboard() {
  const navigate = useNavigate();

  const courses = [
    {
      id: 1,
      name: 'COSC 110',
      fullName: 'Computer Science 110: Intro to Programming',
      labs: 3,
      requestStatus: 'Pending',
      assignedTAs: 1,
      totalTAsNeeded: 3,
      enrollment: 450,
      term: 'Fall 2024'
    },
    {
      id: 2,
      name: 'COSC 210',
      fullName: 'Computer Science 210: Software Construction',
      labs: 2,
      requestStatus: 'Approved',
      assignedTAs: 2,
      totalTAsNeeded: 2,
      enrollment: 280,
      term: 'Fall 2024'
    },
    {
      id: 3,
      name: 'COSC 121',
      fullName: 'Computer Science 121: Models of Computation',
      labs: 2,
      requestStatus: 'Not Requested',
      assignedTAs: 0,
      totalTAsNeeded: 2,
      enrollment: 320,
      term: 'Fall 2024'
    },
  ];
  const assignments = [
    {
      course: 'COSC 110',
      students: [
        { id: 101, name: 'Alice Smith' },
        { id: 102, name: 'Bob Lee' },
      ],
    },
    {
      course: 'COSC 210',
      students: [
        { id: 103, name: 'Charlie Brown' },
      ],
    },
  ];

  const getStatusColor = (status) => {
    switch(status) {
      case 'Approved': return 'text-green-600 bg-green-100';
      case 'Pending': return 'text-yellow-600 bg-yellow-100';
      case 'Not Requested': return 'text-gray-600 bg-gray-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  return (
    <div className="space-y-10">
      <section>
        <h2 className="text-xl font-bold mb-4">My Courses - TA Request Status</h2>
        <div className="overflow-x-auto">
          <table className="min-w-full border text-sm mb-4">
            <thead className="bg-gray-100">
              <tr>
                <th className="p-3 border text-left">Course</th>
                <th className="p-3 border text-center">Enrollment</th>
                <th className="p-3 border text-center"># Labs</th>
                <th className="p-3 border text-center">TAs Assigned</th>
                <th className="p-3 border text-center">Request Status</th>
                <th className="p-3 border text-center">Actions</th>
              </tr>
            </thead>
            <tbody>
              {courses.map((course) => (
                <tr key={course.id} className="hover:bg-gray-50">
                  <td className="p-3 border">
                    <div>
                      <div className="font-medium">{course.name}</div>
                      <div className="text-xs text-gray-600">{course.fullName}</div>
                      <div className="text-xs text-gray-500">{course.term}</div>
                    </div>
                  </td>
                  <td className="p-3 border text-center">{course.enrollment}</td>
                  <td className="p-3 border text-center">{course.labs}</td>
                  <td className="p-3 border text-center">
                    <span className={course.assignedTAs < course.totalTAsNeeded ? 'text-red-600' : 'text-green-600'}>
                      {course.assignedTAs}/{course.totalTAsNeeded}
                    </span>
                  </td>
                  <td className="p-3 border text-center">
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(course.requestStatus)}`}>
                      {course.requestStatus}
                    </span>
                  </td>
                  <td className="p-3 border text-center">
                    <button
                      className="px-3 py-1 bg-blue-600 text-white rounded hover:bg-blue-700 text-sm"
                      onClick={() => navigate(`/instructor/requests?course=${course.id}`)}
                    >
                      {course.requestStatus === 'Not Requested' ? 'Request TAs' : 'Update Request'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      
      <section>
        <h2 className="text-xl font-bold mb-4">Assigned Teaching Assistants</h2>
        <table className="min-w-full border text-sm">
          <thead className="bg-gray-100">
            <tr>
              <th className="p-3 border text-left">Course</th>
              <th className="p-3 border text-left">Assigned Students</th>
            </tr>
          </thead>
          <tbody>
            {assignments.map((row, i) => (
              <tr key={i} className="hover:bg-gray-50">
                <td className="p-3 border font-medium">{row.course}</td>
                <td className="p-3 border">
                  {row.students.length > 0 ? (
                    row.students.map((student, j) => (
                      <span key={student.id}>
                        <button
                          className="text-blue-600 hover:underline mr-2"
                          onClick={() => navigate(`/instructor/review/${student.id}`)}
                        >
                          {student.name}
                        </button>
                        {j < row.students.length - 1 && ', '}
                      </span>
                    ))
                  ) : (
                    <span className="text-gray-500 italic">No TAs assigned yet</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
} 