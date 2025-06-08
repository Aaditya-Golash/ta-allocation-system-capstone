import React, { useState } from 'react';
import { Input } from '../../components/ui/input';
import { Button } from '../../components/ui/button';
import { useNavigate } from 'react-router-dom';

export default function Dashboard() {
  const navigate = useNavigate();
  const [search, setSearch] = useState('');
  const positions = [
    {
      id: 1,
      course: 'CPSC 110',
      description: 'Intro to Computer Science. Help with labs and grading.',
      requirements: ['CPSC 110'],
      eligible: true,
    },
    {
      id: 2,
      course: 'CPSC 210',
      description: 'Software Construction. Assist with labs.',
      requirements: ['CPSC 210'],
      eligible: false,
    },
    {
      id: 3,
      course: 'CPSC 121',
      description: 'Models of Computation. Support tutorials.',
      requirements: ['CPSC 121'],
      eligible: true,
    },
  ];

  const eligiblePositions = positions.filter(pos => pos.eligible && pos.course.toLowerCase().includes(search.toLowerCase()));

  return (
    <div>
      <div className="flex items-center gap-2 mb-6">
        <Input
          type="text"
          placeholder="Search for subject"
          value={search}
          onChange={e => setSearch(e.target.value)}
          className="w-64"
        />
        <Button onClick={() => {}}>Search</Button>
      </div>
      <div className="space-y-4">
        {eligiblePositions.map(pos => (
          <div key={pos.id} className="flex items-center justify-between border rounded bg-white shadow p-4">
            <div>
              <div className="font-semibold text-lg mb-1">{pos.course}</div>
              <div className="mb-2 text-gray-600 max-w-2xl">{pos.description}</div>
              <div className="text-sm text-gray-500">Requirements: {pos.requirements.join(', ')}</div>
            </div>
            <Button className="ml-4" onClick={() => navigate(`/student/position-detail/${pos.id}`)}>Apply Now</Button>
          </div>
        ))}
        {eligiblePositions.length === 0 && (
          <div className="text-gray-500 text-center py-8">No positions found.</div>
        )}
      </div>
    </div>
  );
} 