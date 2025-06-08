import React, { useState } from 'react';
import { Input } from '../../components/ui/input';
import { Button } from '../../components/ui/button';

const gradeOptions = ['A+', 'A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'C-', 'D', 'F'];
const academicLevels = ['Undergraduate', 'Graduate'];
const preferredRoles = ['Lab', 'Tutorial', 'Grading', 'Office Hours'];
const recentOptions = ['Within 1 year', 'Within 2 years', 'Within 3 years', 'Anytime'];

export default function Settings() {
  const [profile, setProfile] = useState({
    name: 'John Doe',
    email: 'john.doe@ubc.ca',
    photo: null,
    notifyApproved: false,
    notifyAssigned: false,
  });
  const [defaults, setDefaults] = useState({
    minGPA: '',
    minGrade: '',
    requireExperience: false,
    howRecent: '',
  });

  const handleProfileChange = (e) => {
    const { name, value, type, checked, files } = e.target;
    setProfile(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : type === 'file' ? files[0] : value
    }));
  };

  const handleDefaultsChange = (e) => {
    const { name, value, type, checked } = e.target;
    setDefaults(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleProfileSubmit = (e) => {
    e.preventDefault();
    alert('Profile updated!');
  };
  const handleDefaultsSubmit = (e) => {
    e.preventDefault();
    alert('Default TA request requirements updated!');
  };

  return (
    <div className="max-w-2xl mx-auto space-y-10">
      <section className="bg-white p-8 rounded shadow">
        <div className="flex items-center gap-6 mb-6">
          <div className="w-20 h-20 rounded-full bg-gray-200 flex items-center justify-center overflow-hidden">
            {profile.photo ? (
              <img src={URL.createObjectURL(profile.photo)} alt="Profile" className="object-cover w-full h-full" />
            ) : (
              <span className="text-gray-400 text-4xl">👤</span>
            )}
          </div>
          <div>
            <div className="text-lg font-semibold">{profile.name}</div>
            <div className="text-gray-600">{profile.email}</div>
          </div>
        </div>
        <form className="space-y-4" onSubmit={handleProfileSubmit}>
          <div>
            <label className="block font-medium mb-1">Name</label>
            <Input type="text" name="name" value={profile.name} onChange={handleProfileChange} />
          </div>
          <div>
            <label className="block font-medium mb-1">Email</label>
            <Input type="email" name="email" value={profile.email} onChange={handleProfileChange} />
          </div>
          <div>
            <label className="block font-medium mb-1">Profile Photo</label>
            <Input type="file" name="photo" accept="image/*" onChange={handleProfileChange} />
          </div>
          <div>
            <label className="block font-medium mb-1">Notification Preferences</label>
            <div className="flex flex-col gap-2 ml-2">
              <label className="flex items-center gap-2">
                <input type="checkbox" name="notifyApproved" checked={profile.notifyApproved} onChange={handleProfileChange} />
                Email me when my TA request is approved
              </label>
              <label className="flex items-center gap-2">
                <input type="checkbox" name="notifyAssigned" checked={profile.notifyAssigned} onChange={handleProfileChange} />
                Email me when TAs are assigned to my course
              </label>
            </div>
          </div>
          <Button type="submit">Save Profile</Button>
        </form>
      </section>
      <section className="bg-white p-8 rounded shadow">
        <h2 className="text-xl font-bold mb-4">Set default TA requirements for new requests</h2>
        <form className="space-y-4" onSubmit={handleDefaultsSubmit}>
          <div>
            <label className="block font-medium mb-1">Minimum Grade Average (GPA)</label>
            <Input type="number" name="minGPA" min={0} max={4.33} step={0.01} value={defaults.minGPA} onChange={handleDefaultsChange} placeholder="e.g. 3.0" />
          </div>
          <div>
            <label className="block font-medium mb-1">Course Grade Minimum</label>
            <select name="minGrade" value={defaults.minGrade} onChange={handleDefaultsChange} className="w-full border rounded p-2">
              <option value="">No minimum</option>
              {gradeOptions.map(g => (
                <option key={g} value={g}>{g}</option>
              ))}
            </select>
          </div>
          <div className="flex items-center gap-2">
            <input type="checkbox" name="requireExperience" checked={defaults.requireExperience} onChange={handleDefaultsChange} id="requireExperience" />
            <label htmlFor="requireExperience" className="font-medium">Require Prior TA Experience</label>
          </div>
          <div>
            <label className="block font-medium mb-1">How recently should the student have taken the course?</label>
            <select name="howRecent" value={defaults.howRecent} onChange={handleDefaultsChange} className="w-full border rounded p-2">
              <option value="">Anytime</option>
              {recentOptions.map(opt => (
                <option key={opt} value={opt}>{opt}</option>
              ))}
            </select>
          </div>
          <Button type="submit">Save Defaults</Button>
        </form>
      </section>
    </div>
  );
} 