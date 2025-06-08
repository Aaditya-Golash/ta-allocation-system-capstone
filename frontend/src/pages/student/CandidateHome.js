import React, { useState } from 'react';
import Modal from '../../components/ui/Modal';

export default function CandidateHome() {
  // Mock data for applications, tasks, and suggested positions
  const [tab, setTab] = useState('inprogress');
  const [modalOpen, setModalOpen] = useState(false);
  const [selectedTask, setSelectedTask] = useState(null);
  const applications = [
    { course: 'CPSC 110', instructor: 'Dr. Smith', date: '2024-05-01', status: 'Under Review', completed: false },
    { course: 'CPSC 121', instructor: 'Dr. Lee', date: '2024-05-03', status: 'Interview Scheduled', completed: false },
    { course: 'CPSC 150', instructor: 'Dr. Brown', date: '2024-04-10', status: 'Accepted', completed: true },
    { course: 'CPSC 200', instructor: 'Dr. White', date: '2024-03-20', status: 'Rejected', completed: true },
  ];
  const tasks = [
    {
      type: 'TA',
      title: 'You have been assigned a TA position!',
      message: 'You have been assigned to TA whatever for whomever. Please either accept or decline by X date.',
    },
    {
      type: 'Proctor',
      title: 'You have been assigned a proctor assignment.',
      message: 'You have been assigned to proctor a final examination.',
    },
  ];
  const suggested = [
    { course: 'CPSC 210', description: 'TA for Software Construction', faculty: 'Science' },
  ];

  const filteredApps = applications.filter(app => tab === 'inprogress' ? !app.completed : app.completed);

  const handleViewAssignment = (task) => {
    setSelectedTask(task);
    setModalOpen(true);
  };

  const handleAccept = () => {
    setModalOpen(false);
    // Add accept logic here
    alert('Assignment accepted!');
  };
  const handleDecline = () => {
    setModalOpen(false);
    // Add decline logic here
    alert('Assignment declined.');
  };

  return (
    <div className="space-y-8">
      <section>
        <h2 className="text-xl font-bold mb-4">My Applications</h2>
        <div className="flex gap-2 mb-2">
          <button
            className={`px-4 py-2 rounded-t ${tab === 'inprogress' ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-700'}`}
            onClick={() => setTab('inprogress')}
          >
            In Progress
          </button>
          <button
            className={`px-4 py-2 rounded-t ${tab === 'completed' ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-700'}`}
            onClick={() => setTab('completed')}
          >
            Completed
          </button>
        </div>
        <table className="min-w-full border text-sm">
          <thead className="bg-gray-100">
            <tr>
              <th className="p-2 border">Course</th>
              <th className="p-2 border">Instructor</th>
              <th className="p-2 border">Submitted</th>
              <th className="p-2 border">Status</th>
            </tr>
          </thead>
          <tbody>
            {filteredApps.map((app, i) => (
              <tr key={i} className="text-center">
                <td className="p-2 border">{app.course}</td>
                <td className="p-2 border">{app.instructor}</td>
                <td className="p-2 border">{app.date}</td>
                <td className="p-2 border">{app.status}</td>
              </tr>
            ))}
            {filteredApps.length === 0 && (
              <tr><td colSpan={4} className="p-4 text-gray-500">No applications found.</td></tr>
            )}
          </tbody>
        </table>
      </section>
      <section>
        <h2 className="text-xl font-bold mb-4">My Tasks</h2>
        <div className="space-y-0">
          {tasks.map((task, i) => (
            <div key={i} className="border-b last:border-b-0 py-4 flex items-center justify-between">
              <div>
                <div className="font-semibold text-lg mb-1">{task.title}</div>
                <div className="text-gray-600 text-sm">{task.message}</div>
              </div>
              <button className="ml-4 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700" onClick={() => handleViewAssignment(task)}>
                View Assignment
              </button>
            </div>
          ))}
        </div>
        <Modal open={modalOpen} onClose={() => setModalOpen(false)} title={selectedTask?.title}>
          <div className="mb-4 text-gray-700">{selectedTask?.message}</div>
          {selectedTask?.type === 'TA' && (
            <div className="flex gap-2 justify-end">
              <button className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700" onClick={handleAccept}>Accept</button>
              <button className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700" onClick={handleDecline}>Decline</button>
            </div>
          )}
          {selectedTask?.type === 'Proctor' && (
            <div className="flex justify-end">
              <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700" onClick={() => setModalOpen(false)}>OK</button>
            </div>
          )}
        </Modal>
      </section>
      <section>
        <h2 className="text-xl font-bold mb-4">Suggested Positions</h2>
        <ul className="space-y-2">
          {suggested.map((pos, i) => (
            <li key={i} className="border p-3 rounded">
              <div className="font-semibold">{pos.course}</div>
              <div className="text-gray-600">{pos.description}</div>
              <button className="mt-2 px-3 py-1 bg-blue-100 rounded hover:bg-blue-200">View Position</button>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
} 