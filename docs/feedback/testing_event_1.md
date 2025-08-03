# Testing Event #1 — 2025.07.15

## Action Items for Testers

### Student
- Sign in → **Email:** `student@gmail.com` | **Password:** `password`
- Apply to a course  
- Accept an offer for a TA position  
- Withdraw the application  

### Instructor
- Sign in → **Email:** `instructor@gmail.com` | **Password:** `password`
- Request a TA for any course  
- Check the details of already requested courses  

### Coordinator
- Sign in → **Email:** `scheduler@gmail.com` | **Password:** `password`
- Activate and deactivate Course TA Requests  
- View TA Requests and Student Applications  
- View application details  
- Schedule students to sections as TAs  

### Admin
- Sign in → **Email:** `admin@gmail.com` | **Password:** `password`
- Set the term and application dates, and activate the term  
- Create a new user  
- Search for the created user  
- Deactivate the user  

---

# Feature Suggestions & UX Improvements


## Login and Signup
- `abc@def.ca` didn’t work for signup  
  - *Note (Joshua): This may be intentional — the validator checks if the domain (the `@___` part) is real.*
- Add “Show Password” button in signup/login  
- Cached login issue  
- Don't clear password field; email input needs more specific validation  

## Admin
- Add an identifier to user accounts  
- Combine roles into a single display  
- For inactive users: add option to remove or hide  
- "Create Term": consider a dedicated page or collapsible section — current UI feels cluttered  
- Admin search feature  
- Admin user accounts didn’t update correctly  
- Admin edit functionality not working  
- Admin should be able to view user profiles  
- Apply on Admin page: either show errors or allow apply with incomplete data  
- Admin Courses page link doesn’t work  
- Clarify: What’s the difference between Academic Term and Application Term?  

## Coordinator
- Validate number of TAs assigned per course  
- "View Request" doesn’t work with Thermodynamics class  
- Number of TAs should be determined by hours  
- A student is always shown in the Coordinator view (unexpected behavior)  
- Coordinator Portal → Clicked on a student → “Statistics” causes error (invalid ID)  
- When viewing a specific student, flow is confusing  
- TA assignment flow is unclear — going to an edit page first is not intuitive  
- Clicking on a course in the Coordinator dashboard should show course details  
- "View Request" doesn’t work  
- Add a "Decline" button for requests  
- "Activate/Deactivate" in Student Applications should be "Accept/Reject"  

## Student
- Applications should be filtered by department  
- Toast popup on Apply action  
- Student getting 403 error  
- Students should not access course application directly — that’s for TA Coordinators  
- Availability should be shown on the student dashboard  
- Availability input should be drag-and-drop  
- Clarify student names in the portal  
- Dashboard: “View Application” should appear only if one exists  
- Students won't understand current portal settings — needs clarification  
- Hide or indicate courses already applied to on the student homepage  

## Instructor
- TA Request form: "Minimum Rating" field should be optional  
- Course not showing up in the TA Request form  
- Skill selection not working on TA Request form  
- Missing course list in TA Request form  
- TA Rating: add a hint (e.g., scale from 1–5)  
- "How recently taken" field needs better instructions  
- Instructor portal not showing course reactivation option  
- Placeholder text missing for “Minimum TA Rating”  

## General
- CSS should be consistent on the home page  
- "Elementary Statistics" and "Thermodynamics" classes broken — missing IDs  
- Make dashboards more identifiable (clear indication of user role)  
- Make title clickable (site title/logo should link to dashboard or home)  

