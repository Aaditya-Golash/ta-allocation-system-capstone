import React, { useState } from 'react';
import { Button } from '../../components/ui/button';

const mockAssignments = [
  { ta: 'Abby Smith', course: 'Computer Science 304: Intro to Databases' },
  { ta: 'Alex Apple', course: 'Computer Science 101: Intro to Programming' },
  { ta: 'New York', course: 'Computer Science 222: Data Structures' },
  { ta: 'Sarah Tops', course: 'Computer Science 301: Data Analytics' },
];

export default function Assignments() {
  const [filter, setFilter] = useState('');
  const filteredAssignments = mockAssignments.filter(a => a.course.toLowerCase().includes(filter.toLowerCase()));

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <h2 className="text-2xl font-bold mb-4">Assignments</h2>
      <div className="flex justify-end mb-2">
        <input
          type="text"
          placeholder="Search by course name"
          className="border rounded p-2 w-64"
          value={filter}
          onChange={e => setFilter(e.target.value)}
        />
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full border text-sm mb-4">
          <thead className="bg-gray-100">
            <tr>
              <th className="p-2 border">Student Name</th>
              <th className="p-2 border">Course</th>
              <th className="p-2 border"></th>
              <th className="p-2 border"></th>
            </tr>
          </thead>
          <tbody>
            {filteredAssignments.map((a, i) => (
              <tr key={i} className="text-center">
                <td className="p-2 border">{a.ta}</td>
                <td className="p-2 border">{a.course}</td>
                <td className="p-2 border"><Button size="sm" onClick={() => alert('Edit assignment')}>Edit</Button></td>
                <td className="p-2 border"><Button size="sm" variant="destructive" onClick={() => alert('Delete assignment')}>Delete</Button></td>
              </tr>
            ))}
            {filteredAssignments.length === 0 && (
              <tr><td colSpan={4} className="p-4 text-gray-500">No assignments found.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
} 