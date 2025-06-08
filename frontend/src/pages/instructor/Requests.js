import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';

const mockCourses = [
  { 
    id: 1, 
    name: 'COSC 110',
    fullName: 'Computer Science 110: Intro to Programming',
    department: 'Computer Science',
    term: 'Fall 2024',
    enrollment: 450,
    suggestedTAs: 3,
    instructor: 'Dr. Smith'
  },
  { 
    id: 2, 
    name: 'COSC 210',
    fullName: 'Computer Science 210: Software Construction', 
    department: 'Computer Science',
    term: 'Fall 2024',
    enrollment: 280,
    suggestedTAs: 2,
    instructor: 'Dr. Johnson'
  },
  { 
    id: 3, 
    name: 'COSC 121',
    fullName: 'Computer Science 121: Models of Computation',
    department: 'Computer Science', 
    term: 'Fall 2024',
    enrollment: 320,
    suggestedTAs: 2,
    instructor: 'Dr. Lee'
  },
];

const gradeOptions = ['A+', 'A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'C-', 'D', 'F'];
const recentOptions = ['Within 1 year', 'Within 2 years', 'Within 3 years', 'Anytime'];
const academicLevels = ['Undergraduate', 'Graduate'];
const preferredRoles = ['Lab', 'Tutorial', 'Grading', 'Office Hours'];

export default function Requests() {
  const [searchParams] = useSearchParams();
  const [form, setForm] = useState({
    course: '',
    courseId: '',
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
  const [selectedCourseInfo, setSelectedCourseInfo] = useState(null);

  useEffect(() => {
   
    const courseParam = searchParams.get('course');
    if (courseParam) {
      const courseId = parseInt(courseParam);
      const courseInfo = mockCourses.find(c => c.id === courseId);
      
      if (courseInfo) {
        setForm(prev => ({
          ...prev,
          course: courseInfo.name,
          courseId: courseInfo.id,
          numTAs: courseInfo.suggestedTAs 
        }));
        setSelectedCourseInfo(courseInfo);
      }
    }
  }, [searchParams]);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setForm(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));

 
    if (name === 'course') {
      const courseInfo = mockCourses.find(c => c.name === value);
      if (courseInfo) {
        setSelectedCourseInfo(courseInfo);
        setForm(prev => ({
          ...prev,
          courseId: courseInfo.id,
          numTAs: courseInfo.suggestedTAs
        }));
      } else {
        setSelectedCourseInfo(null);
        setForm(prev => ({
          ...prev,
          courseId: '',
          numTAs: 1
        }));
      }
    }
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
    console.log('TA Request submitted:', form);
    alert('TA Request submitted!');
  };

  return (
    <div className="max-w-2xl mx-auto bg-white p-8 rounded shadow">
      <h2 className="text-2xl font-bold mb-6">TA Request Form</h2>
      
      
      {selectedCourseInfo && (
        <div className="mb-6 p-4 bg-blue-50 border border-blue-200 rounded">
          <h3 className="font-semibold text-blue-800 mb-2">Course Information</h3>
          <div className="text-sm space-y-1">
            <p><span className="font-medium">Course:</span> {selectedCourseInfo.fullName}</p>
            <p><span className="font-medium">Term:</span> {selectedCourseInfo.term}</p>
            <p><span className="font-medium">Enrollment:</span> {selectedCourseInfo.enrollment} students</p>
            <p><span className="font-medium">Instructor:</span> {selectedCourseInfo.instructor}</p>
            <p><span className="font-medium">Suggested TAs:</span> {selectedCourseInfo.suggestedTAs}</p>
          </div>
        </div>
      )}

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
          {selectedCourseInfo && (
            <p className="text-sm text-gray-600 mt-1">
              Suggested: {selectedCourseInfo.suggestedTAs} TAs (based on {selectedCourseInfo.enrollment} students)
            </p>
          )}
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