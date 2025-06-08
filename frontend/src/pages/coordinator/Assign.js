import React, { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { Button } from '../../components/ui/button';
const eligibleTAs = [
  { id: '12345', name: 'Alex Chen' },
  { id: '23456', name: 'Sam Patel' },
  { id: '34567', name: 'Jordan Lee' },
  { id: '45678', name: 'Sammie Madar' },
];
const mockLabSections = [
  { lab: '001', time: '10:00-12:00', day: 'Wednesday', status: 'Unfilled', ta: null },
  { lab: '002', time: '10:00-12:00', day: 'Thursday', status: 'Filled', ta: 'Alex Chen', taId: '12345' },
  { lab: '003', time: '10:00-12:00', day: 'Monday', status: 'Unfilled', ta: null },
  { lab: '004', time: '10:00-12:00', day: 'Tuesday', status: 'Filled', ta: 'Sammie Madar', taId: '45678' },
];
const daysOfWeek = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'];
const timesOfDay = ['08:00-10:00', '10:00-12:00', '12:00-2:00', '2:00-4:00', '4:00-6:00'];
export default function Assign() {
  const navigate = useNavigate();
  const location = useLocation();
  const prefill = location.state || {};
  const isPrefilled = Boolean(location.state);
  const [requireCourse, setRequireCourse] = useState(
    isPrefilled && typeof prefill.requireCourse !== 'undefined' ? prefill.requireCourse : false
  );
  const [requireExperience, setRequireExperience] = useState(
    isPrefilled && typeof prefill.requireExperience !== 'undefined' ? prefill.requireExperience : false
  );
  const [filters, setFilters] = useState({
    days: [],
    times: [],
  });
  const [assignments, setAssignments] = useState(mockLabSections);
  const handleDayChange = (day) => {
    setFilters(prev => ({
      ...prev,
      days: prev.days.includes(day)
        ? prev.days.filter(d => d !== day)
        : [...prev.days, day],
    }));
  };
  const handleTimeChange = (time) => {
    setFilters(prev => ({
      ...prev,
      times: prev.times.includes(time)
        ? prev.times.filter(t => t !== time)
        : [...prev.times, time],
    }));
  };
  const handleAssignTA = (labIdx, taId) => {
    const ta = eligibleTAs.find(t => t.id === taId);
    setAssignments(prev => prev.map((lab, idx) =>
      idx === labIdx ? { ...lab, status: 'Filled', ta: ta.name, taId: ta.id } : lab
    ));
  };
  return (
    <div className="max-w-4xl mx-auto bg-white p-8 rounded shadow space-y-8">
      <h2 className="text-2xl font-bold mb-4">Assignment</h2>
      <form className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-8">
        <div className="space-y-4">
          <div>
            <label className="block font-medium mb-1">Course</label>
            <input className="w-full border rounded p-2" value={prefill.course || ''} readOnly={!!prefill.course} placeholder="Select course" />
          </div>
          <div>
            <label className="block font-medium mb-1">Section</label>
            <input className="w-full border rounded p-2" value={prefill.section || ''} readOnly={!!prefill.section} placeholder="Section" />
          </div>
          <div>
            <label className="block font-medium mb-1">Professor</label>
            <input className="w-full border rounded p-2" value={prefill.instructor || ''} readOnly={!!prefill.instructor} placeholder="Professor" />
          </div>
          <div>
            <label className="block font-medium mb-1">Number of Requested TAs</label>
            <input className="w-full border rounded p-2" value={prefill.labs || ''} readOnly={!!prefill.labs} placeholder="Number of TAs" />
          </div>
          <div>
            <label className="block font-medium mb-1">Does the student need to have taken the course before?</label>
            <div className="flex gap-4">
              <label>
                <input
                  type="radio"
                  checked={isPrefilled ? prefill.requireCourse === true : requireCourse === true}
                  readOnly={isPrefilled}
                  disabled={isPrefilled}
                  onChange={() => !isPrefilled && setRequireCourse(true)}
                /> Yes
              </label>
              <label>
                <input
                  type="radio"
                  checked={isPrefilled ? prefill.requireCourse === false : requireCourse === false}
                  readOnly={isPrefilled}
                  disabled={isPrefilled}
                  onChange={() => !isPrefilled && setRequireCourse(false)}
                /> No
              </label>
            </div>
          </div>
          <div>
            <label className="block font-medium mb-1">Minimum Grade in this Course</label>
            <input className="w-full border rounded p-2" value={prefill.minGrade || ''} readOnly={!!prefill.minGrade} placeholder="Minimum Grade" />
          </div>
          <div>
            <label className="block font-medium mb-1">How recently should the TA have taken this course?</label>
            <input className="w-full border rounded p-2" value={prefill.howRecent || ''} readOnly={!!prefill.howRecent} placeholder="How recent" />
          </div>
          <div>
            <label className="block font-medium mb-1">Required Academic Level</label>
            <input className="w-full border rounded p-2" value={prefill.academicLevel || ''} readOnly={!!prefill.academicLevel} placeholder="Academic Level" />
          </div>
          <div>
            <label className="block font-medium mb-1">Is Previous TA Experience Preferred?</label>
            <div className="flex gap-4">
              <label>
                <input
                  type="radio"
                  checked={isPrefilled ? prefill.requireExperience === true : requireExperience === true}
                  readOnly={isPrefilled}
                  disabled={isPrefilled}
                  onChange={() => !isPrefilled && setRequireExperience(true)}
                /> Yes
              </label>
              <label>
                <input
                  type="radio"
                  checked={isPrefilled ? prefill.requireExperience === false : requireExperience === false}
                  readOnly={isPrefilled}
                  disabled={isPrefilled}
                  onChange={() => !isPrefilled && setRequireExperience(false)}
                /> No
              </label>
            </div>
          </div>
          <div>
            <label className="block font-medium mb-1">Minimum TA Rating</label>
            <input className="w-full border rounded p-2" value={prefill.minRating || 'Not Applicable'} readOnly />
          </div>
        </div>
        <div className="space-y-4">
          <div>
            <label className="block font-medium mb-1">Day(s) Available:</label>
            <div className="flex flex-col gap-1">
              {daysOfWeek.map(day => (
                <label key={day} className="flex items-center gap-2">
                  <input type="checkbox" checked={filters.days.includes(day)} onChange={() => handleDayChange(day)} /> {day}
                </label>
              ))}
            </div>
          </div>
          <div>
            <label className="block font-medium mb-1">Time(s) Available:</label>
            <div className="flex flex-col gap-1">
              {timesOfDay.map(time => (
                <label key={time} className="flex items-center gap-2">
                  <input type="checkbox" checked={filters.times.includes(time)} onChange={() => handleTimeChange(time)} /> {time}
                </label>
              ))}
            </div>
          </div>
        </div>
      </form>
      <div>
        <h3 className="text-lg font-semibold mb-2">Lab Sections</h3>
        <table className="min-w-full border text-sm mb-4">
          <thead className="bg-gray-100">
            <tr>
              <th className="p-2 border">Lab Number</th>
              <th className="p-2 border">Time</th>
              <th className="p-2 border">Day</th>
              <th className="p-2 border">Status</th>
              <th className="p-2 border">Teaching Assistant</th>
            </tr>
          </thead>
          <tbody>
            {assignments.map((lab, idx) => (
              <tr key={lab.lab} className="text-center">
                <td className="p-2 border">{lab.lab}</td>
                <td className="p-2 border">{lab.time}</td>
                <td className="p-2 border">{lab.day}</td>
                <td className="p-2 border">{lab.status}</td>
                <td className="p-2 border">
                  {lab.status === 'Filled' && lab.ta ? (
                    <Button variant="link" onClick={() => navigate(`/coordinator/student/${lab.taId}`)}>{lab.ta}</Button>
                  ) : (
                    <select
                      className="border rounded p-1"
                      value={lab.taId || ''}
                      onChange={e => handleAssignTA(idx, e.target.value)}
                    >
                      <option value="">Select TA</option>
                      {eligibleTAs.map(ta => (
                        <option key={ta.id} value={ta.id}>{ta.name}</option>
                      ))}
                    </select>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="flex justify-end">
        <Button onClick={() => alert('Assignments saved!')}>Apply</Button>
      </div>
    </div>
  );
} 