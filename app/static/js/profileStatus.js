export function checkProfileStatus() {
    const hasProfile = localStorage.getItem('hasProfile');
    const profileTitle = document.getElementById('profile-title');
    const profileSubtitle = document.getElementById('profile-subtitle');
    const submitButton = document.getElementById('submit-button');

    if (profileTitle && profileSubtitle && submitButton) {
        if (hasProfile === 'true') {
            profileTitle.textContent = 'Edit Your Profile';
            profileSubtitle.textContent = 'Update your information and preferences';
            submitButton.textContent = 'Update Profile';
        } else {
            profileTitle.textContent = 'Build Your Profile';
            profileSubtitle.textContent = 'Complete your profile to start applying for TA positions';
            submitButton.textContent = 'Save Profile';
        }
    }
}