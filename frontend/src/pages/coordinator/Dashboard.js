import React, { useState } from 'react';
import { Button } from '../../components/ui/button';
import Modal from '../../components/ui/Modal';

const mockRequests = [
  {
    id: 1,
    course: 'Computer Science 304: Intro to Databases',
    section: '001',
    instructor: 'Ramon Lawrence',
    labs: 4,
    status: 'Not Requested',
    assignedTAs: 0,
    assignedTAsTotal: 4,
    requirements: { minGPA: 3.0, minGrade: 'A-', requireExperience: true, howRecent: 'Within 2 years' },
  },
  {
    id: 2,
    course: 'Computer Science 110: Intro to Programming',
    section: '002',
    instructor: 'Sarah Ross',
    labs: 3,
    status: 'In Progress',
    assignedTAs: 1,
    assignedTAsTotal: 3,
    requirements: { minGPA: 2.7, minGrade: 'B', requireExperience: false, howRecent: 'Anytime' },
  },
  {
    id: 3,
    course: 'Physics 202: Optics',
    section: '003',
    instructor: 'Chris Madar',
    labs: 2,
    status: 'Filled',
    assignedTAs: 2,
    assignedTAsTotal: 2,
    requirements: { minGPA: 2.5, minGrade: 'C+', requireExperience: false, howRecent: 'Within 3 years' },
  },
];

const mockApplications = [
  { name: 'Alex Chen', id: '12345', courses: 'COSC 101', status: 'Pending' },
  { name: 'Sam Patel', id: '23456', courses: 'MATH 201', status: 'Unassigned' },
  { name: 'Jordan Lee', id: '34567', courses: 'COSC 101', status: 'Pending' },
  { name: 'Sammie Madar', id: '12534', courses: 'COSC 101', status: 'Assigned' },
  { name: 'Lucy Bradford', id: '09875', courses: 'COSC 211', status: 'Unassigned' },
  { name: 'Tim Jackson', id: '25645', courses: 'COSC 110', status: 'Pending' },
  { name: 'Chris Scully', id: '24454345', courses: 'MATH 200', status: 'Unassigned' },
  { name: 'Jack Matua', id: '23875', courses: 'MATH 303', status: 'Assigned' },
  { name: 'Salem Boyd', id: '23875', courses: 'MATH 303', status: 'Pending' },
  { name: 'Olivia McKnight', id: '2742893', courses: 'PHYS 202', status: 'Pending' },
];

const mockIssues = [
  'CPSC 210: No eligible applicants',
  'CPSC 110: Declined position offer',
];

export default function Dashboard() {
  const [modalOpen, setModalOpen] = useState(false);
  const [selectedRequest, setSelectedRequest] = useState(null);

  const handleViewDetails = (request) => {
    setSelectedRequest(request);
    setModalOpen(true);
  };

  return (
    <div className="space-y-10">
      {/* Requested TAs Table */}
      <section>
        <h2 className="text-xl font-bold mb-4">Requested TA's</h2>
        <div className="overflow-x-auto">
          <table className="min-w-full border text-sm mb-4">
            <thead className="bg-gray-100">
              <tr>
                <th className="p-2 border">Course</th>
                <th className="p-2 border">Section</th>
                <th className="p-2 border">Instructor</th>
                <th className="p-2 border">Number of Labs</th>
                <th className="p-2 border">Status</th>
                <th className="p-2 border">Number of assigned TAs</th>
                <th className="p-2 border"></th>
              </tr>
            </thead>
            <tbody>
              {mockRequests.map((req) => (
                <tr key={req.id} className="text-center">
                  <td className="p-2 border">{req.course}</td>
                  <td className="p-2 border">{req.section}</td>
                  <td className="p-2 border">{req.instructor}</td>
                  <td className="p-2 border">{req.labs}</td>
                  <td className="p-2 border">{req.status}</td>
                  <td className="p-2 border">
                    <div className="flex items-center gap-2">
                      <div className="w-24 h-3 bg-gray-200 rounded">
                        <div
                          className="h-3 bg-blue-500 rounded"
                          style={{ width: `${(req.assignedTAs / req.assignedTAsTotal) * 100}%` }}
                        ></div>
                      </div>
                      <span className="text-xs">{req.assignedTAs}/{req.assignedTAsTotal}</span>
                    </div>
                  </td>
                  <td className="p-2 border text-right">
                    <Button size="sm" className="w-24" onClick={() => handleViewDetails(req)}>
                      View Details
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      {/* TA Applications Table */}
      <section>
        <h2 className="text-xl font-bold mb-4">TA Applications</h2>
        <div className="overflow-x-auto">
          <table className="min-w-full border text-sm mb-2">
            <thead className="bg-gray-100">
              <tr>
                <th className="p-2 border">Name</th>
                <th className="p-2 border">ID</th>
                <th className="p-2 border">Applied for</th>
                <th className="p-2 border">Status</th>
              </tr>
            </thead>
            <tbody>
              {mockApplications.map((app, i) => (
                <tr key={i} className="text-center">
                  <td className="p-2 border">{app.name}</td>
                  <td className="p-2 border">{app.id}</td>
                  <td className="p-2 border">{app.courses}</td>
                  <td className="p-2 border">{app.status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="flex gap-8 mt-4">
          <div className="border rounded px-4 py-2 text-center text-blue-700 bg-blue-50 cursor-pointer hover:bg-blue-100">
            Positions with no applications: <span className="font-bold">1</span>
          </div>
          <div className="border rounded px-4 py-2 text-center text-blue-700 bg-blue-50 cursor-pointer hover:bg-blue-100">
            Declined Applications: <span className="font-bold">7</span>
          </div>
        </div>
      </section>
      
      {/* View Details Modal */}
      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title={selectedRequest ? `TA Requirements for ${selectedRequest.course}` : ''}>
        {selectedRequest && (
          <div className="space-y-6">
            <div className="text-lg font-semibold">Professor: <span className="font-normal">{selectedRequest.instructor}</span></div>
            <div>
              <div className="font-semibold mb-1">Responsibilities</div>
              <div className="text-gray-700 text-sm mb-2">
                Lorem ipsum dolor sit amet, consectetur adipiscing elit. Pellentesque euismod, nisi eu consectetur consectetur, nisl nisi consectetur nisi, euismod euismod nisi nisi euismod. Etiam vitae nisi sit amet lorem accumsan porta. Suspendisse potenti. Integer euismod, nisi eu consectetur consectetur, nisl nisi consectetur nisi, euismod euismod nisi nisi euismod.
              </div>
            </div>
            <div>
              <div className="font-semibold mb-1">Requirements</div>
              <ul className="list-disc list-inside ml-4 text-sm">
                <li>Must have taken the following: {selectedRequest.course}</li>
                <li>Minimum Grade: {selectedRequest.requirements.minGrade}</li>
                <li>Minimum GPA: {selectedRequest.requirements.minGPA}</li>
                <li>Prior TA Experience: {selectedRequest.requirements.requireExperience ? 'Required' : 'Not required'}</li>
                <li>How recently taken: {selectedRequest.requirements.howRecent}</li>
              </ul>
            </div>
            <div className="flex flex-wrap gap-4 justify-center mt-8">
              <Button variant="destructive" className="w-40" onClick={() => alert('Delete request')}>Delete Request</Button>
              <Button variant="outline" className="w-40" onClick={() => alert('Contact Professor')}>Contact Professor</Button>
              <Button variant="secondary" className="w-40" onClick={() => alert('Edit Request')}>Edit Request</Button>
              <Button className="w-40" onClick={() => alert('Assign TAs')}>Assign TA's</Button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
} 