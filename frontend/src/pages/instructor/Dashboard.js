import React from 'react';
import { useNavigate } from 'react-router-dom';

export default function InstructorDashboard() {
  const navigate = useNavigate();
  // Mock data for courses and assignments
  const courses = [
    {
      id: 1,
      name: 'CPSC 110',
      labs: 3,
      requestStatus: 'Pending',
      assignedTAs: 1,
    },
    {
      id: 2,
      name: 'CPSC 210',
      labs: 2,
      requestStatus: 'Approved',
      assignedTAs: 2,
    },
  ];
  const assignments = [
    {
      course: 'CPSC 110',
      students: [
        { id: 101, name: 'Alice Smith' },
        { id: 102, name: 'Bob Lee' },
      ],
    },
    {
      course: 'CPSC 210',
      students: [
        { id: 103, name: 'Charlie Brown' },
      ],
    },
  ];

  return (
    <div className="space-y-10">
      {/* TA Request Status Table */}
      <section>
        <h2 className="text-xl font-bold mb-4">TA Request Status</h2>
        <table className="min-w-full border text-sm mb-4">
          <thead className="bg-gray-100">
            <tr>
              <th className="p-2 border">Course</th>
              <th className="p-2 border"># Labs</th>
              <th className="p-2 border">Request Status</th>
              <th className="p-2 border">Assigned TAs</th>
              <th className="p-2 border"></th>
            </tr>
          </thead>
          <tbody>
            {courses.map((course) => (
              <tr key={course.id} className="text-center">
                <td className="p-2 border">{course.name}</td>
                <td className="p-2 border">{course.labs}</td>
                <td className="p-2 border">{course.requestStatus}</td>
                <td className="p-2 border">{course.assignedTAs}</td>
                <td className="p-2 border">
                  <button
                    className="px-3 py-1 bg-blue-600 text-white rounded hover:bg-blue-700"
                    onClick={() => navigate(`/instructor/requests?course=${course.id}`)}
                  >
                    Request
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      {/* Assigned Students Table */}
      <section>
        <h2 className="text-xl font-bold mb-4">Assigned Students</h2>
        <table className="min-w-full border text-sm">
          <thead className="bg-gray-100">
            <tr>
              <th className="p-2 border">Course</th>
              <th className="p-2 border">Assigned Students</th>
            </tr>
          </thead>
          <tbody>
            {assignments.map((row, i) => (
              <tr key={i} className="text-center">
                <td className="p-2 border">{row.course}</td>
                <td className="p-2 border">
                  {row.students.map((student, j) => (
                    <span key={student.id}>
                      <button
                        className="text-blue-600 hover:underline mr-2"
                        onClick={() => navigate(`/instructor/review/${student.id}`)}
                      >
                        {student.name}
                      </button>
                      {j < row.students.length - 1 && ', '}
                    </span>
                  ))}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
} 