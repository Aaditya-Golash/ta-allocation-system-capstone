import React, { useState } from 'react';
import { Button } from '../../components/ui/button';

const mockCourses = [
  { name: 'Computer Science 304: Intro to Databases', instructor: 'Ramon Lawrence' },
  { name: 'Computer Science 101: Intro to Programming', instructor: 'Ben Chu' },
  { name: 'Computer Science 222: Data Structures', instructor: 'Rowan Bell' },
  { name: 'Computer Science 314: Computer Graphics', instructor: 'Husnath Mohamed' },
  { name: 'Computer Science 421: Network Science', instructor: 'Arina Blake' },
  { name: 'MATH125: Pre-Calculus', instructor: 'Sophia Taylor' },
  { name: 'PHYS201: Thermodynamics', instructor: 'Eugene Okafor' },
  { name: 'PHYS301: Electricity and Magnetism', instructor: 'Mira Okafor' },
  { name: 'STAT230: Introductory Statistics', instructor: 'Emily Tanaka' },
  { name: 'STAT406: Environmetrics', instructor: 'Jasper Singh' },
  { name: 'MATH200: Calculus III', instructor: 'Nico Moretti' },
  { name: 'MATH311: Abstract Algebra I', instructor: 'Caleb Menara' },
];

export default function Courses() {
  const [filter, setFilter] = useState('');
  const filteredCourses = mockCourses.filter(c => c.instructor.toLowerCase().includes(filter.toLowerCase()));

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <h2 className="text-2xl font-bold mb-4">Courses</h2>
      <div className="flex justify-end mb-2">
        <input
          type="text"
          placeholder="Filter by instructor name"
          className="border rounded p-2 w-64"
          value={filter}
          onChange={e => setFilter(e.target.value)}
        />
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full border text-sm mb-4">
          <thead className="bg-gray-100">
            <tr>
              <th className="p-2 border">Name</th>
              <th className="p-2 border">Instructor</th>
              <th className="p-2 border"></th>
              <th className="p-2 border"></th>
              <th className="p-2 border"></th>
            </tr>
          </thead>
          <tbody>
            {filteredCourses.map((c, i) => (
              <tr key={i} className="text-center">
                <td className="p-2 border text-left">{c.name}</td>
                <td className="p-2 border">{c.instructor}</td>
                <td className="p-2 border"><Button size="sm" onClick={() => alert('View course details')}>View</Button></td>
                <td className="p-2 border"><Button size="sm" onClick={() => alert('Edit course')}>Edit</Button></td>
                <td className="p-2 border"><Button size="sm" variant="destructive" onClick={() => alert('Remove course')}>Remove</Button></td>
              </tr>
            ))}
            {filteredCourses.length === 0 && (
              <tr><td colSpan={5} className="p-4 text-gray-500">No courses found.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
} 