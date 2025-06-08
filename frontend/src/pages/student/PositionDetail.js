import React from 'react';
import { useParams, Link } from 'react-router-dom';

const mockPositions = [
  {
    id: 1,
    course: 'COSC 110: Intro to Computer Science',
    professor: 'Dr. Smith',
    responsibilities: 'Lead labs, grade assignments, hold office hours.',
    requirements: ['Computer Science 110: Intro to Programming', 'Mathematics 120: Intro to Calculus'],
    description: 'As a TA for COSC 110, you will help students in labs, grade assignments, and hold office hours. You will work closely with the instructor and other TAs to ensure students have a great learning experience.'
  },
  {
    id: 3,
    course: 'COSC 121: Models of Computation',
    professor: 'Dr. Lee',
    responsibilities: 'Support tutorials, assist with grading, answer student questions.',
    requirements: ['COSC 121'],
    description: 'TA will support tutorial sessions, help with grading, and answer student questions about course material.'
  }
];

export default function PositionDetail() {
  const { id } = useParams();
  const position = mockPositions.find(p => p.id === Number(id));

  if (!position) {
    return <div className="text-center text-gray-500">Position not found.</div>;
  }

  return (
    <div className="max-w-2xl mx-auto bg-white p-8 rounded shadow">
      <div className="mb-4">
        <Link to="/student/dashboard" className="text-blue-600 hover:underline">Home</Link> &nbsp;/&nbsp; <span className="text-gray-600">TA Position</span>
      </div>
      <h2 className="text-2xl font-bold mb-2">TA for {position.course}</h2>
      <div className="mb-2 text-gray-700"><span className="font-semibold">Professor:</span> {position.professor}</div>
      <div className="mb-4 text-gray-600">{position.description}</div>
      <div className="mb-4">
        <span className="font-semibold">Responsibilities</span>
        <div className="border p-3 mt-1 bg-gray-50 rounded text-sm">
          {position.responsibilities}
        </div>
      </div>
      <div className="mb-6">
        <span className="font-semibold">Required Courses</span>
        <ul className="list-disc list-inside ml-4 mt-1">
          {position.requirements.map((req, i) => (
            <li key={i}>{req}</li>
          ))}
        </ul>
      </div>
      <div className="flex justify-end">
        <button className="px-6 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">Apply</button>
      </div>
    </div>
  );
} 