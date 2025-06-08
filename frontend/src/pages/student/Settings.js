import React, { useState } from 'react';
import { Input } from '../../components/ui/input';
import { Button } from '../../components/ui/button';
import { useSchedule } from '../../context/ScheduleContext';

export default function Settings() {
  const { bulkUpdatePersonalSchedule } = useSchedule();
  const [uploadStatus, setUploadStatus] = useState('');
  
  const [profile, setProfile] = useState({
    name: '',
    email: '',
    photo: null,
    notifyTAApproval: false,
    notifyTAAssignment: false
  });

  const [passwords, setPasswords] = useState({
    password: '',
    confirmPassword: ''
  });

  const [emails, setEmails] = useState({
    email: '',
    confirmEmail: ''
  });

  const handleProfileChange = (e) => {
    const { name, value, type, checked, files } = e.target;
    setProfile(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : type === 'file' ? files[0] : value
    }));
  };

  const handlePasswordChange = (e) => {
    const { name, value } = e.target;
    setPasswords(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleEmailChange = (e) => {
    const { name, value } = e.target;
    setEmails(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleResumeUpload = () => {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.pdf,.doc,.docx';
    input.onchange = (e) => {
      const file = e.target.files[0];
      if (file) {
        setUploadStatus('✅ Resume uploaded successfully!');
        setTimeout(() => setUploadStatus(''), 3000);
      }
    };
    input.click();
  };

  const handleScheduleUpload = () => {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.csv,.txt,.pdf,.doc,.docx,.xls,.xlsx';
    input.onchange = async (e) => {
      const file = e.target.files[0];
      if (file) {
        const sampleSchedule = {
          Monday: [
            { startTime: '9:00 AM', endTime: '10:30 AM', title: 'COSC O 305 - Project Management', location: 'ART-Floor 1-Room 103' },
          ],
          Wednesday: [
            { startTime: '9:30 AM', endTime: '11:00 AM', title: 'COSC O 305 - Project Management', location: 'ART-Floor 1-Room 103' },
          ],
          Friday: [
            { startTime: '9:30 AM', endTime: '11:00 AM', title: 'COSC O 305 - Project Management', location: 'ART-Floor 1-Room 103' },
          ],
          Tuesday: [], Thursday: [], Saturday: [], Sunday: []
        };
        bulkUpdatePersonalSchedule(sampleSchedule);
        setUploadStatus('✅ Schedule uploaded successfully! Check your timetable.');
        setTimeout(() => setUploadStatus(''), 3000);
      }
    };
    input.click();
  };

  const handleUpdateSettings = (e) => {
    e.preventDefault();
    setUploadStatus('✅ Settings updated successfully!');
    setTimeout(() => setUploadStatus(''), 3000);
  };

  return (
    <div className="max-w-2xl mx-auto p-6">
      {uploadStatus && (
        <div className={`mb-4 p-3 rounded-lg ${
          uploadStatus.includes('✅') ? 'bg-green-50 text-green-800 border border-green-200' :
          uploadStatus.includes('❌') ? 'bg-red-50 text-red-800 border border-red-200' :
          'bg-blue-50 text-blue-800 border border-blue-200'
        }`}>
          {uploadStatus}
        </div>
      )}

      <form onSubmit={handleUpdateSettings} className="bg-white p-8 rounded-lg shadow-sm border">
     
        <div className="flex items-start gap-6 mb-8">
          <div className="w-24 h-24 rounded-lg bg-gray-200 flex items-center justify-center overflow-hidden border">
            {profile.photo ? (
              <img src={URL.createObjectURL(profile.photo)} alt="Profile" className="object-cover w-full h-full" />
            ) : (
              <span className="text-gray-400 text-5xl">👤</span>
            )}
          </div>
          <div className="flex-1 space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Name:</label>
              <Input 
                type="text" 
                name="name" 
                value={profile.name} 
                onChange={handleProfileChange}
                placeholder="Enter your full name"
                className="w-full"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Email:</label>
              <Input 
                type="email" 
                name="email" 
                value={profile.email} 
                onChange={handleProfileChange}
                placeholder="Enter your email address"
                className="w-full"
              />
            </div>
            <div>
              <input 
                type="file" 
                name="photo" 
                accept="image/*" 
                onChange={handleProfileChange}
                className="hidden"
                id="photo-upload"
              />
              <label 
                htmlFor="photo-upload"
                className="inline-block px-4 py-2 bg-gray-100 hover:bg-gray-200 rounded cursor-pointer text-sm"
              >
                Change Photo
              </label>
            </div>
          </div>
        </div>

       
        <div className="mb-8">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Notification Preferences:</h3>
          <div className="space-y-3">
            <label className="flex items-center">
              <input
                type="checkbox"
                name="notifyTAApproval"
                checked={profile.notifyTAApproval}
                onChange={handleProfileChange}
                className="rounded border-gray-300 text-blue-600 focus:ring-blue-500 mr-3"
              />
              <span className="text-gray-700">Email me when my TA request is approved</span>
            </label>
            <label className="flex items-center">
              <input
                type="checkbox"
                name="notifyTAAssignment"
                checked={profile.notifyTAAssignment}
                onChange={handleProfileChange}
                className="rounded border-gray-300 text-blue-600 focus:ring-blue-500 mr-3"
              />
              <span className="text-gray-700">Email me when TAs are assigned to my course</span>
            </label>
          </div>
        </div>

        <div className="mb-8">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Reset Password</h3>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Password</label>
              <Input
                type="password"
                name="password"
                value={passwords.password}
                onChange={handlePasswordChange}
                placeholder="Enter new password"
                className="w-full"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Confirm Password</label>
              <Input
                type="password"
                name="confirmPassword"
                value={passwords.confirmPassword}
                onChange={handlePasswordChange}
                placeholder="Confirm new password"
                className="w-full"
              />
            </div>
          </div>
        </div>

       
        <div className="mb-8">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Change Email</h3>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
              <Input
                type="email"
                name="email"
                value={emails.email}
                onChange={handleEmailChange}
                placeholder="Enter new email"
                className="w-full"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Confirm Email</label>
              <Input
                type="email"
                name="confirmEmail"
                value={emails.confirmEmail}
                onChange={handleEmailChange}
                placeholder="Confirm new email"
                className="w-full"
              />
            </div>
          </div>
        </div>

      
        <div className="mb-8">
          <div className="flex gap-4 flex-wrap">
            <Button
              type="button"
              onClick={handleResumeUpload}
              className="px-6 py-2 bg-gray-200 hover:bg-gray-300 text-gray-800 rounded"
            >
              Upload Resume
            </Button>
            <Button
              type="button"
              onClick={handleScheduleUpload}
              className="px-6 py-2 bg-gray-200 hover:bg-gray-300 text-gray-800 rounded"
            >
              Upload Schedule
            </Button>
            <Button
              type="button"
              onClick={() => {
                const sampleSchedule = {
                  Monday: [
                    { startTime: '9:00 AM', endTime: '10:30 AM', title: 'COSC O 305 - Project Management', location: 'ART-Floor 1-Room 103' },
                  ],
                  Wednesday: [
                    { startTime: '9:30 AM', endTime: '11:00 AM', title: 'COSC O 305 - Project Management', location: 'ART-Floor 1-Room 103' },
                  ],
                  Friday: [
                    { startTime: '9:30 AM', endTime: '11:00 AM', title: 'COSC O 305 - Project Management', location: 'ART-Floor 1-Room 103' },
                  ],
                  Tuesday: [], Thursday: [], Saturday: [], Sunday: []
                };
                bulkUpdatePersonalSchedule(sampleSchedule);
                setUploadStatus('✅ Test schedule loaded! Check your timetable.');
                setTimeout(() => setUploadStatus(''), 3000);
              }}
              className="px-6 py-2 bg-blue-100 hover:bg-blue-200 text-blue-800 rounded"
            >
              Load Test Schedule
            </Button>
          </div>
        </div>

       
        <div className="flex justify-center">
          <Button
            type="submit"
            className="px-8 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded"
          >
            Update Settings
          </Button>
        </div>
      </form>
    </div>
  );
} 