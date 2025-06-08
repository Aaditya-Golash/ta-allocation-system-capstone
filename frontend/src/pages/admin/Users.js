import React, { useState } from 'react';
import { Button } from '../../components/ui/button';

const mockStudents = [
  { name: 'Abby Smith', email: 'a.smith@email.com', resume: true, availability: true },
  { name: 'Hannah Lemon', email: 'h.lemon@email.com', resume: false, availability: false },
  { name: 'Alex Apple', email: 'a.apple@email.com', resume: true, availability: false },
  { name: 'Jaden Hayden', email: 'j.hayden@email.com', resume: false, availability: true },
  { name: 'Robert Yok', email: 'r.yok@email.com', resume: true, availability: true },
  { name: 'Buddy Elf', email: 'b.elf@email.com', resume: false, availability: false },
  { name: 'Kilo Meters', email: 'k.meters@email.com', resume: true, availability: true },
  { name: 'Base Ball', email: 'b.ball@email.com', resume: false, availability: false },
  { name: 'Sarah Tops', email: 's.tops@email.com', resume: true, availability: true },
  { name: 'New York', email: 'n.york@email.com', resume: false, availability: false },
];
const mockInstructors = [
  { name: 'Dr. John Doe', email: 'j.doe@university.edu' },
  { name: 'Dr. Jane Smith', email: 'j.smith@university.edu' },
];
const mockCoordinators = [
  { name: 'Sam Coordinator', email: 'sam.coord@university.edu' },
  { name: 'Alex Admin', email: 'alex.admin@university.edu' },
];
const userTypes = [
  { key: 'students', label: 'Students' },
  { key: 'instructors', label: 'Instructors' },
  { key: 'coordinators', label: 'TA Coordinators' },
];
export default function Users() {
  const [tab, setTab] = useState('students');
  const [filter, setFilter] = useState('');
  let users = [];
  if (tab === 'students') users = mockStudents;
  if (tab === 'instructors') users = mockInstructors;
  if (tab === 'coordinators') users = mockCoordinators;
  const filteredUsers = users.filter(u => u.name.toLowerCase().includes(filter.toLowerCase()));
  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <h2 className="text-2xl font-bold mb-4">User Accounts</h2>
      <div className="flex gap-4 mb-4">
        {userTypes.map(type => (
          <Button
            key={type.key}
            variant={tab === type.key ? 'default' : 'outline'}
            onClick={() => setTab(type.key)}
          >
            {type.label}
          </Button>
        ))}
      </div>
      <div className="flex justify-between items-center mb-2">
        <div></div>
        <input
          type="text"
          placeholder={`Search ${userTypes.find(t => t.key === tab).label}`}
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
              <th className="p-2 border">Email</th>
              {tab === 'students' && <th className="p-2 border">Resume</th>}
              {tab === 'students' && <th className="p-2 border">Availability</th>}
              <th className="p-2 border"></th>
              <th className="p-2 border"></th>
            </tr>
          </thead>
          <tbody>
            {filteredUsers.map((u, i) => (
              <tr key={i} className="text-center">
                <td className="p-2 border text-left">
                  <a href="#" className="text-blue-600 hover:underline">{u.name}</a>
                </td>
                <td className="p-2 border">{u.email}</td>
                {tab === 'students' && <td className="p-2 border"><input type="checkbox" checked={u.resume} readOnly /></td>}
                {tab === 'students' && <td className="p-2 border"><input type="checkbox" checked={u.availability} readOnly /></td>}
                <td className="p-2 border"><Button size="sm" onClick={() => alert('Edit user')}>Edit</Button></td>
                <td className="p-2 border"><Button size="sm" variant="destructive" onClick={() => alert('Deactivate user')}>Deactivate</Button></td>
              </tr>
            ))}
            {filteredUsers.length === 0 && (
              <tr><td colSpan={tab === 'students' ? 6 : 4} className="p-4 text-gray-500">No users found.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
} 