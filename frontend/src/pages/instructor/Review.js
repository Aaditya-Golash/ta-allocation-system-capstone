import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Button } from '../../components/ui/button';
import Modal from '../../components/ui/Modal';

// Mock student/course data
const students = [
  { id: 101, name: 'Alice Smith', course: 'CPSC 110', year: '3rd', program: 'Computer Science' },
  { id: 102, name: 'Bob Lee', course: 'CPSC 110', year: '2nd', program: 'Software Engineering' },
  { id: 103, name: 'Charlie Brown', course: 'CPSC 210', year: '4th', program: 'Computer Science' },
];

const previousReviews = {
  101: [
    { reviewer: 'Dr. Lee', rating: 5, comments: 'Excellent TA, very reliable.' },
    { reviewer: 'Dr. White', rating: 4, comments: 'Good communication and helpful in labs.' },
  ],
  102: [],
  103: [
    { reviewer: 'Dr. Smith', rating: 3, comments: 'Average performance, could improve punctuality.' },
  ],
};

const likertQuestions = [
  'Reliability',
  'Communication',
  'Subject Knowledge',
  'Professionalism',
];

export default function Review() {
  const { studentId } = useParams();
  const navigate = useNavigate();
  const student = students.find(s => s.id === Number(studentId));
  const reviews = previousReviews[studentId] || [];
  const [modalOpen, setModalOpen] = useState(false);
  const [likert, setLikert] = useState({});
  const [comments, setComments] = useState('');

  const handleLikertChange = (question, value) => {
    setLikert(prev => ({ ...prev, [question]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    // Save review logic here
    setModalOpen(false);
    alert('Review submitted!');
  };

  if (!student) {
    return <div className="text-center text-gray-500">Student not found.</div>;
  }

  return (
    <div className="max-w-xl mx-auto bg-white p-8 rounded shadow">
      <h2 className="text-2xl font-bold mb-2">Review for {student.name}</h2>
      <div className="mb-2 text-gray-700">Course: {student.course}</div>
      <div className="mb-2 text-gray-700">Year: {student.year}</div>
      <div className="mb-4 text-gray-700">Program: {student.program}</div>
      <h3 className="text-lg font-semibold mb-2">Previous Reviews</h3>
      {reviews.length === 0 ? (
        <div className="mb-4 text-gray-500">No previous reviews.</div>
      ) : (
        <ul className="mb-4 space-y-2">
          {reviews.map((r, i) => (
            <li key={i} className="border rounded p-3">
              <div className="font-medium">Reviewer: {r.reviewer}</div>
              <div>Rating: <span className="font-semibold">{r.rating}</span> / 5</div>
              <div className="text-gray-600">{r.comments}</div>
            </li>
          ))}
        </ul>
      )}
      <Button onClick={() => setModalOpen(true)}>Leave a Review</Button>
      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title={`Leave a Review for ${student.name}`}>
        <form onSubmit={handleSubmit} className="space-y-4">
          {likertQuestions.map(q => (
            <div key={q}>
              <label className="block font-medium mb-1">{q}</label>
              <div className="flex gap-2">
                {[1,2,3,4,5].map(val => (
                  <label key={val} className="flex flex-col items-center">
                    <input
                      type="radio"
                      name={q}
                      value={val}
                      checked={likert[q] === String(val)}
                      onChange={e => handleLikertChange(q, e.target.value)}
                      required
                    />
                    <span className="text-xs">{val}</span>
                  </label>
                ))}
              </div>
            </div>
          ))}
          <div>
            <label className="block font-medium mb-1">Comments</label>
            <textarea
              className="w-full border rounded p-2"
              rows={4}
              value={comments}
              onChange={e => setComments(e.target.value)}
              placeholder="Write your feedback here..."
              required
            />
          </div>
          <div className="flex justify-end">
            <Button type="submit">Submit Review</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
} 