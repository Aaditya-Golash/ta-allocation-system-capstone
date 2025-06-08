import React from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Button } from '../../components/ui/button';

const students = [
  {
    id: '12345',
    name: 'Alex Chen',
    email: 'alex.chen@ubc.ca',
    program: 'Computer Science',
    year: '3rd',
    photo: null,
    rating: 4.5,
    experiences: [
      { course: 'COSC 101', term: '2023W', role: 'Lab TA' },
      { course: 'COSC 110', term: '2022W', role: 'Grader' },
    ],
    applications: [
      { course: 'COSC 101', status: 'Pending', id: 'app1' },
      { course: 'MATH 201', status: 'Unassigned', id: 'app2' },
    ],
  },
];

export default function StudentProfile() {
  const { studentId } = useParams();
  const navigate = useNavigate();
  const student = students.find(s => s.id === studentId);

  if (!student) {
    return <div className="text-center text-gray-500">Student not found.</div>;
  }

  return (
    <div className="max-w-2xl mx-auto bg-white p-8 rounded shadow space-y-8">
      <div className="flex items-center gap-6 mb-6">
        <div className="w-20 h-20 rounded-full bg-gray-200 flex items-center justify-center overflow-hidden">
          {student.photo ? (
            <img src={student.photo} alt="Profile" className="object-cover w-full h-full" />
          ) : (
            <span className="text-gray-400 text-4xl">👤</span>
          )}
        </div>
        <div>
          <div className="text-lg font-semibold">{student.name}</div>
          <div className="text-gray-600">{student.email}</div>
        </div>
      </div>
      <div className="mb-2">
        <span className="font-medium">Program:</span> {student.program}
      </div>
      <div className="mb-2">
        <span className="font-medium">Year:</span> {student.year}
      </div>
      <div className="mb-4">
        <span className="font-medium">TA Rating:</span> {'★'.repeat(Math.round(student.rating))}{' '}
        <span className="text-gray-500">({student.rating})</span>
      </div>
      <div className="mb-4">
        <h3 className="font-semibold mb-2">Previous TA Experiences</h3>
        <ul className="list-disc list-inside ml-4">
          {student.experiences.map((exp, i) => (
            <li key={i}>{exp.course} ({exp.term}) - {exp.role}</li>
          ))}
        </ul>
      </div>
      <div className="mb-4">
        <h3 className="font-semibold mb-2">Current Applications</h3>
        <table className="min-w-full border text-sm mb-2">
          <thead className="bg-gray-100">
            <tr>
              <th className="p-2 border">Course</th>
              <th className="p-2 border">Status</th>
              <th className="p-2 border"></th>
            </tr>
          </thead>
          <tbody>
            {student.applications.map(app => (
              <tr key={app.id} className="text-center">
                <td className="p-2 border">{app.course}</td>
                <td className="p-2 border">{app.status}</td>
                <td className="p-2 border">
                  <Button size="sm" variant="destructive" onClick={() => alert('Delete application')}>Delete Application</Button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="flex gap-4 justify-end">
        <Button variant="destructive" onClick={() => alert('Remove student from portal')}>Remove Student</Button>
        <Button variant="outline" onClick={() => alert('Contact applicant')}>Contact Applicant</Button>
      </div>
    </div>
  );
} 