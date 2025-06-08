import React, { useState } from 'react';
import { Button } from '../../components/ui/button';
const mockReviews = [
  { ta: 'Abby Smith', instructor: 'Ramon Lawrence', course: 'Computer Science 304: Intro to Databases' },
  { ta: 'Alex Apple', instructor: 'Shan Du', course: 'Computer Science 101: Intro to Programming' },
  { ta: 'New York', instructor: 'Bowen Hui', course: 'Computer Science 222: Data Structures' },
  { ta: 'Sarah Tops', instructor: 'Mostafa Mohamed', course: 'Computer Science 301: Data Analytics' },
];
export default function Reviews() {
  const [filter, setFilter] = useState('');
  const filteredReviews = mockReviews.filter(r => r.ta.toLowerCase().includes(filter.toLowerCase()));

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <h2 className="text-2xl font-bold mb-4">Reviews</h2>
      <div className="flex justify-end mb-2">
        <input
          type="text"
          placeholder="Search by student name"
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
              <th className="p-2 border">Instructor Name</th>
              <th className="p-2 border">Course</th>
              <th className="p-2 border"></th>
              <th className="p-2 border"></th>
            </tr>
          </thead>
          <tbody>
            {filteredReviews.map((r, i) => (
              <tr key={i} className="text-center">
                <td className="p-2 border">{r.ta}</td>
                <td className="p-2 border">{r.instructor}</td>
                <td className="p-2 border">{r.course}</td>
                <td className="p-2 border"><Button size="sm" onClick={() => alert('Edit review')}>Edit</Button></td>
                <td className="p-2 border"><Button size="sm" variant="destructive" onClick={() => alert('Delete review')}>Delete</Button></td>
              </tr>
            ))}
            {filteredReviews.length === 0 && (
              <tr><td colSpan={5} className="p-4 text-gray-500">No reviews found.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
} 