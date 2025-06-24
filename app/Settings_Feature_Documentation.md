# Settings Feature Documentation

## Overview

This module introduces a user settings page under `/settings`, where authenticated users can:

- Change their name, date of birth, and email
- Update their password securely (by confirming the old one)
- Toggle between light and dark UI themes
- Upload a profile picture

---

## How to Use

1. Navigate to `http://localhost:5000/settings`
2. Fill in any of the following fields to update:
   - Name (First + Last)
   - Date of Birth (Date Picker)
   - Email (must be unique)
   - Old password + new password + confirmation
   - Profile Picture (.png/.jpg)
   - Theme (dropdown: Light / Dark)
3. Click **Update**. Success or error messages will appear.

> Note: Profile picture is stored as binary and its filename is saved for display.

---

## How to Test

### Unit Tests

Tests for this feature are located at:
```
backend/tests/test_settings.py
```

To run:
```bash
cd backend
pytest tests/test_settings.py -v
```

### What is Tested

- ✅ Changing theme
- ✅ Changing password (valid and invalid cases)
- ✅ Preventing reuse of an existing email
- ✅ Updating user fields correctly

All tests use a SQLite in-memory DB to avoid side effects.

---

## Future Improvements

- Integrate `@jwt_required()` and replace `user_id = 1` with `get_jwt_identity()`
- Display uploaded profile picture in UI
- Improve file type validation frontend/backend side

---

© UBC TA Allocation System – Team 7