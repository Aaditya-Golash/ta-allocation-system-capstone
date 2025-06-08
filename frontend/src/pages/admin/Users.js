import React, { useState } from 'react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import Modal from '../../components/ui/Modal';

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
  const [showAddModal, setShowAddModal] = useState(false);
  const [users, setUsers] = useState({
    students: mockStudents,
    instructors: mockInstructors,
    coordinators: mockCoordinators
  });
  const [newUser, setNewUser] = useState({
    name: '',
    email: '',
    userType: 'students',
 
    resume: false,
    availability: false,
    
    studentNumber: '',
    program: '',
    year: '',
    department: ''
  });
  const [errors, setErrors] = useState({});

  let currentUsers = [];
  if (tab === 'students') currentUsers = users.students;
  if (tab === 'instructors') currentUsers = users.instructors;
  if (tab === 'coordinators') currentUsers = users.coordinators;
  
  const filteredUsers = currentUsers.filter(u => u.name.toLowerCase().includes(filter.toLowerCase()));

  const validateForm = () => {
    const newErrors = {};
    if (!newUser.name.trim()) {
      newErrors.name = 'Name is required';
    }
    if (!newUser.email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(newUser.email)) {
      newErrors.email = 'Please enter a valid email address';
    }
    
    const allUsers = [...users.students, ...users.instructors, ...users.coordinators];
    if (allUsers.some(user => user.email.toLowerCase() === newUser.email.toLowerCase())) {
      newErrors.email = 'Email already exists';
    }

    if (newUser.userType === 'students') {
      if (!newUser.studentNumber.trim()) {
        newErrors.studentNumber = 'Student number is required';
      }
      if (!newUser.program.trim()) {
        newErrors.program = 'Program is required';
      }
      if (!newUser.year.trim()) {
        newErrors.year = 'Year is required';
      }
    }

    if (newUser.userType === 'instructors' || newUser.userType === 'coordinators') {
      if (!newUser.department.trim()) {
        newErrors.department = 'Department is required';
      }
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    setNewUser(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleSelectChange = (field, value) => {
    setNewUser(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleAddUser = (e) => {
    e.preventDefault();
    if (!validateForm()) {
      return;
    }

    const userToAdd = {
      name: newUser.name,
      email: newUser.email,
      ...(newUser.userType === 'students' && {
        resume: newUser.resume,
        availability: newUser.availability,
        studentNumber: newUser.studentNumber,
        program: newUser.program,
        year: newUser.year
      }),
      ...(newUser.userType !== 'students' && {
        department: newUser.department
      })
    };

    setUsers(prev => ({
      ...prev,
      [newUser.userType]: [...prev[newUser.userType], userToAdd]
    }));


    setNewUser({
      name: '',
      email: '',
      userType: 'students',
      resume: false,
      availability: false,
      studentNumber: '',
      program: '',
      year: '',
      department: ''
    });
    setErrors({});
    setShowAddModal(false);
    
   
    alert(`${userToAdd.name} has been added successfully!`);
  };

  const handleOpenAddModal = () => {
    setNewUser(prev => ({ ...prev, userType: tab }));
    setShowAddModal(true);
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold">User Accounts</h2>
        <Button onClick={handleOpenAddModal}>Add User</Button>
      </div>
      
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

      {/* Add User Modal */}
      <Modal open={showAddModal} onClose={() => setShowAddModal(false)} title="Add New User">
        <form onSubmit={handleAddUser} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="userType">User Type</Label>
            <Select
              value={newUser.userType}
              onValueChange={(value) => handleSelectChange('userType', value)}
            >
              <SelectTrigger>
                <SelectValue placeholder="Select user type" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="students">Student</SelectItem>
                <SelectItem value="instructors">Instructor</SelectItem>
                <SelectItem value="coordinators">TA Coordinator</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="name">Full Name</Label>
              <Input
                id="name"
                name="name"
                value={newUser.name}
                onChange={handleInputChange}
                placeholder="Enter full name"
                className={errors.name ? 'border-red-500' : ''}
              />
              {errors.name && (
                <p className="text-sm text-red-500">{errors.name}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="email">Email</Label>
              <Input
                id="email"
                name="email"
                type="email"
                value={newUser.email}
                onChange={handleInputChange}
                placeholder="Enter email address"
                className={errors.email ? 'border-red-500' : ''}
              />
              {errors.email && (
                <p className="text-sm text-red-500">{errors.email}</p>
              )}
            </div>
          </div>

        
          {newUser.userType === 'students' && (
            <>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="studentNumber">Student Number</Label>
                  <Input
                    id="studentNumber"
                    name="studentNumber"
                    value={newUser.studentNumber}
                    onChange={handleInputChange}
                    placeholder="Enter student number"
                    className={errors.studentNumber ? 'border-red-500' : ''}
                  />
                  {errors.studentNumber && (
                    <p className="text-sm text-red-500">{errors.studentNumber}</p>
                  )}
                </div>

                <div className="space-y-2">
                  <Label htmlFor="program">Program</Label>
                  <Select
                    value={newUser.program}
                    onValueChange={(value) => handleSelectChange('program', value)}
                  >
                    <SelectTrigger className={errors.program ? 'border-red-500' : ''}>
                      <SelectValue placeholder="Select program" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="Computer Science">Computer Science</SelectItem>
                      <SelectItem value="Software Engineering">Software Engineering</SelectItem>
                      <SelectItem value="Computer Engineering">Computer Engineering</SelectItem>
                      <SelectItem value="Mathematics">Mathematics</SelectItem>
                      <SelectItem value="Physics">Physics</SelectItem>
                      <SelectItem value="Statistics">Statistics</SelectItem>
                      <SelectItem value="Other">Other</SelectItem>
                    </SelectContent>
                  </Select>
                  {errors.program && (
                    <p className="text-sm text-red-500">{errors.program}</p>
                  )}
                </div>
              </div>

              <div className="space-y-2">
                <Label htmlFor="year">Academic Year</Label>
                <Select
                  value={newUser.year}
                  onValueChange={(value) => handleSelectChange('year', value)}
                >
                  <SelectTrigger className={errors.year ? 'border-red-500' : ''}>
                    <SelectValue placeholder="Select year" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="1st Year">1st Year</SelectItem>
                    <SelectItem value="2nd Year">2nd Year</SelectItem>
                    <SelectItem value="3rd Year">3rd Year</SelectItem>
                    <SelectItem value="4th Year">4th Year</SelectItem>
                    <SelectItem value="5th Year">5th Year</SelectItem>
                    <SelectItem value="Graduate">Graduate</SelectItem>
                  </SelectContent>
                </Select>
                {errors.year && (
                  <p className="text-sm text-red-500">{errors.year}</p>
                )}
              </div>

              <div className="space-y-2">
                <Label>Initial Status</Label>
                <div className="flex gap-6">
                  <label className="flex items-center space-x-2">
                    <input
                      type="checkbox"
                      name="resume"
                      checked={newUser.resume}
                      onChange={handleInputChange}
                    />
                    <span className="text-sm">Resume Submitted</span>
                  </label>
                  <label className="flex items-center space-x-2">
                    <input
                      type="checkbox"
                      name="availability"
                      checked={newUser.availability}
                      onChange={handleInputChange}
                    />
                    <span className="text-sm">Availability Submitted</span>
                  </label>
                </div>
              </div>
            </>
          )}

          {/* Instructor/Coordinator fields */}
          {(newUser.userType === 'instructors' || newUser.userType === 'coordinators') && (
            <div className="space-y-2">
              <Label htmlFor="department">Department</Label>
              <Select
                value={newUser.department}
                onValueChange={(value) => handleSelectChange('department', value)}
              >
                <SelectTrigger className={errors.department ? 'border-red-500' : ''}>
                  <SelectValue placeholder="Select department" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="Computer Science">Computer Science</SelectItem>
                  <SelectItem value="Mathematics">Mathematics</SelectItem>
                  <SelectItem value="Physics">Physics</SelectItem>
                  <SelectItem value="Statistics">Statistics</SelectItem>
                  <SelectItem value="Engineering">Engineering</SelectItem>
                  <SelectItem value="Other">Other</SelectItem>
                </SelectContent>
              </Select>
              {errors.department && (
                <p className="text-sm text-red-500">{errors.department}</p>
              )}
            </div>
          )}

          <div className="flex justify-end gap-3 pt-4">
            <Button
              type="button"
              variant="outline"
              onClick={() => setShowAddModal(false)}
            >
              Cancel
            </Button>
            <Button type="submit">Add User</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
} 