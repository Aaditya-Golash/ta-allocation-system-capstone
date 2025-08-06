import { describe, it, expect, beforeEach, afterEach } from 'vitest';
import { checkProfileStatus } from '../profileStatus';

describe('checkProfileStatus', () => {
  let container;

  beforeEach(() => {
    container = document.createElement('div');
    container.innerHTML = `
      <h1 id="profile-title"></h1>
      <p id="profile-subtitle"></p>
      <button id="submit-button"></button>
    `;
    document.body.appendChild(container);
  });

  afterEach(() => {
    localStorage.clear();
    document.body.removeChild(container);
  });

  it('should set fields for a new profile', () => {
    localStorage.setItem('hasProfile', 'false');
    checkProfileStatus();

    expect(document.getElementById('profile-title').textContent).toBe('Build Your Profile');
    expect(document.getElementById('profile-subtitle').textContent).toBe('Complete your profile to start applying for TA positions');
    expect(document.getElementById('submit-button').textContent).toBe('Save Profile');
  });

  it('should set fields for an existing profile', () => {
    localStorage.setItem('hasProfile', 'true');
    checkProfileStatus();

    expect(document.getElementById('profile-title').textContent).toBe('Edit Your Profile');
    expect(document.getElementById('profile-subtitle').textContent).toBe('Update your information and preferences');
    expect(document.getElementById('submit-button').textContent).toBe('Update Profile');
  });
});
