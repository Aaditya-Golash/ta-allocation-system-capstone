import React, { useState } from 'react';
import { Input } from '../../components/ui/input';
import { Button } from '../../components/ui/button';

export default function Settings() {
  const [profile, setProfile] = useState({
    name: 'Jane Student',
    email: 'jane.student@ubc.ca',
    photo: null,
    password: '',
    emailPref: 'all',
  });

  const handleProfileChange = (e) => {
    const { name, value, type, files } = e.target;
    setProfile(prev => ({
      ...prev,
      [name]: type === 'file' ? files[0] : value
    }));
  };

  const handleProfileSubmit = (e) => {
    e.preventDefault();
    alert('Profile updated!');
  };

  return (
    <div className="max-w-xl mx-auto space-y-8">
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
            <label className="block font-medium mb-1">Password</label>
            <Input type="password" name="password" value={profile.password} onChange={handleProfileChange} />
          </div>
          <div>
            <label className="block font-medium mb-1">Email Preferences</label>
            <select name="emailPref" value={profile.emailPref} onChange={handleProfileChange} className="w-full border rounded p-2">
              <option value="all">All notifications</option>
              <option value="important">Only important updates</option>
              <option value="none">No emails</option>
            </select>
          </div>
          <Button type="submit">Save Profile</Button>
        </form>
      </section>
      <section className="bg-white p-8 rounded shadow">
        <h2 className="text-xl font-bold mb-4">Upload Schedule & Resume</h2>
        <form className="space-y-4">
          <div>
            <label className="block font-medium mb-1">Upload Schedule</label>
            <Input type="file" accept=".pdf,.doc,.docx,.xls,.xlsx" />
          </div>
          <div>
            <label className="block font-medium mb-1">Upload Resume</label>
            <Input type="file" accept=".pdf,.doc,.docx" />
          </div>
        </form>
      </section>
    </div>
  );
} 