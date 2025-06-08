import React, { useState, useRef } from 'react';
import { Button } from '../../components/ui/button';

export default function Settings() {
  const [form, setForm] = useState({
    name: '',
    email: '',
    password: '',
    confirmPassword: '',
    newEmail: '',
    confirmNewEmail: '',
  });
  const [profilePhoto, setProfilePhoto] = useState(null);
  const fileInputRef = useRef();

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handlePhotoChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setProfilePhoto(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const handlePhotoClick = () => {
    fileInputRef.current.click();
  };

  const handleSubmit = (e) => {
    e.preventDefault();

    alert('Settings updated!');
  };

  return (
    <div className="max-w-2xl mx-auto bg-white p-8 rounded shadow">
      <h2 className="text-2xl font-bold mb-6">Settings</h2>
      <form onSubmit={handleSubmit} className="space-y-8">
       
        <div className="flex items-center gap-6">
          <div className="flex flex-col items-center gap-2">
            <div className="w-24 h-24 rounded-full bg-gray-200 flex items-center justify-center overflow-hidden border cursor-pointer" onClick={handlePhotoClick} title="Click to change photo">
              {profilePhoto ? (
                <img src={profilePhoto} alt="Profile" className="object-cover w-full h-full" />
              ) : (
                <span className="text-gray-400 text-4xl">👤</span>
              )}
            </div>
            <input
              type="file"
              accept="image/*"
              ref={fileInputRef}
              style={{ display: 'none' }}
              onChange={handlePhotoChange}
            />
            <Button type="button" variant="outline" size="sm" onClick={handlePhotoClick}>
              {profilePhoto ? 'Change Photo' : 'Upload Photo'}
            </Button>
          </div>
          <div className="flex-1 space-y-2">
            <div>
              <label className="block text-sm font-medium mb-1">Name:</label>
              <input
                type="text"
                name="name"
                value={form.name}
                onChange={handleChange}
                className="w-full border rounded p-2"
                placeholder="Enter your name"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Email:</label>
              <input
                type="email"
                name="email"
                value={form.email}
                onChange={handleChange}
                className="w-full border rounded p-2"
                placeholder="Enter your email"
              />
            </div>
          </div>
        </div>

        
        <div>
          <label className="block text-lg font-semibold mb-2">Reset Password</label>
          <input
            type="password"
            name="password"
            value={form.password}
            onChange={handleChange}
            className="w-full border rounded p-2 mb-2"
            placeholder="Password"
          />
          <input
            type="password"
            name="confirmPassword"
            value={form.confirmPassword}
            onChange={handleChange}
            className="w-full border rounded p-2"
            placeholder="Confirm Password"
          />
        </div>
        <div>
          <label className="block text-lg font-semibold mb-2">Change Email</label>
          <input
            type="email"
            name="newEmail"
            value={form.newEmail}
            onChange={handleChange}
            className="w-full border rounded p-2 mb-2"
            placeholder="New Email"
          />
          <input
            type="email"
            name="confirmNewEmail"
            value={form.confirmNewEmail}
            onChange={handleChange}
            className="w-full border rounded p-2"
            placeholder="Confirm Email"
          />
        </div>

        <div className="flex justify-end">
          <Button type="submit" className="px-6">Update Settings</Button>
        </div>
      </form>
    </div>
  );
} 