import React, { useState } from 'react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';

const mockCourses = [
  { id: 1, name: 'CPSC 110' },
  { id: 2, name: 'CPSC 210' },
  { id: 3, name: 'CPSC 121' },
];

const gradeOptions = ['A+', 'A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'C-', 'D', 'F'];
const recentOptions = ['Within 1 year', 'Within 2 years', 'Within 3 years', 'Anytime'];
const academicLevels = ['Undergraduate', 'Graduate'];
const preferredRoles = ['Lab', 'Tutorial', 'Grading', 'Office Hours'];

export default function Requests() {
  const [form, setForm] = useState({
    course: '',
    numTAs: 1,
    minGPA: '',
    mustHaveTaken: false,
    minGrade: '',
    howRecent: '',
    academicLevel: '',
    hasTAdBefore: false,
    minRating: '',
    roles: [],
  });

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setForm(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleRoleChange = (role) => {
    setForm(prev => ({
      ...prev,
      roles: prev.roles.includes(role)
        ? prev.roles.filter(r => r !== role)
        : [...prev.roles, role]
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    // Submit logic here
    alert('TA Request submitted!');
  };

  return (
    <div className="max-w-2xl mx-auto bg-white p-8 rounded shadow">
      <h2 className="text-2xl font-bold mb-6">TA Request Form</h2>
      <form onSubmit={handleSubmit} className="space-y-6">
        <div>
          <label className="block font-medium mb-1">Course</label>
          <select
            name="course"
            value={form.course}
            onChange={handleChange}
            className="w-full border rounded p-2"
            required
          >
            <option value="">Select course</option>
            {mockCourses.map(c => (
              <option key={c.id} value={c.name}>{c.name}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block font-medium mb-1">Number of TAs Required</label>
          <Input
            type="number"
            name="numTAs"
            min={1}
            value={form.numTAs}
            onChange={handleChange}
            required
          />
        </div>
        <div>
          <label className="block font-medium mb-1">Minimum GPA</label>
          <Input
            type="number"
            name="minGPA"
            min={0}
            max={4.33}
            step={0.01}
            value={form.minGPA}
            onChange={handleChange}
            placeholder="e.g. 3.0"
          />
        </div>
        <div className="flex items-center gap-2">
          <input
            type="checkbox"
            name="mustHaveTaken"
            checked={form.mustHaveTaken}
            onChange={handleChange}
            id="mustHaveTaken"
          />
          <label htmlFor="mustHaveTaken" className="font-medium">Must have taken the course before</label>
        </div>
        <div>
          <label className="block font-medium mb-1">Minimum Grade in Course</label>
          <select
            name="minGrade"
            value={form.minGrade}
            onChange={handleChange}
            className="w-full border rounded p-2"
          >
            <option value="">No minimum</option>
            {gradeOptions.map(g => (
              <option key={g} value={g}>{g}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block font-medium mb-1">How Recently Taken</label>
          <select
            name="howRecent"
            value={form.howRecent}
            onChange={handleChange}
            className="w-full border rounded p-2"
          >
            <option value="">Anytime</option>
            {recentOptions.map(opt => (
              <option key={opt} value={opt}>{opt}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block font-medium mb-1">Required Academic Level</label>
          <select
            name="academicLevel"
            value={form.academicLevel}
            onChange={handleChange}
            className="w-full border rounded p-2"
          >
            <option value="">Any</option>
            {academicLevels.map(level => (
              <option key={level} value={level}>{level}</option>
            ))}
          </select>
        </div>
        <div className="flex items-center gap-2">
          <input
            type="checkbox"
            name="hasTAdBefore"
            checked={form.hasTAdBefore}
            onChange={handleChange}
            id="hasTAdBefore"
          />
          <label htmlFor="hasTAdBefore" className="font-medium">Student must have TA'd before</label>
        </div>
        <div>
          <label className="block font-medium mb-1">Minimum Previous TA Rating</label>
          <Input
            type="number"
            name="minRating"
            min={1}
            max={5}
            step={0.1}
            value={form.minRating}
            onChange={handleChange}
            placeholder="e.g. 4.0"
            disabled={!form.hasTAdBefore}
          />
        </div>
        <div>
          <label className="block font-medium mb-1">Preferred Roles</label>
          <div className="flex flex-wrap gap-2">
            {preferredRoles.map(role => (
              <label key={role} className="flex items-center gap-1">
                <input
                  type="checkbox"
                  checked={form.roles.includes(role)}
                  onChange={() => handleRoleChange(role)}
                />
                {role}
              </label>
            ))}
          </div>
        </div>
        <Button type="submit">Submit Request</Button>
      </form>
    </div>
  );
} 