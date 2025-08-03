# Testing Event #2 — 2025.07.29

## Action Items for Testers

### Student
- Sign in → **Email:** `student@gmail.com` | **Password:** `password`
- Go through the course list on the dashboard and apply to a course

### Instructor
- Sign in → **Email:** `instructor@gmail.com` | **Password:** `password`
- Request a TA for any course

### Coordinator
- Sign in → **Email:** `coordinatortas@gmail.com` | **Password:** `password`
- Pick one student application and assign them to lab sections as a TA

### Admin
- Sign in → **Email:** `adm.tas31@gmail.com` | **Password:** `password`
- Create a new user  
- Promote an instructor to a scheduler (add Scheduler role)


<h2 style="background-color: #f8d7da; padding: 5px; border-radius: 4px;">High Priority: Bugfix</h2>

- **Missing Badges (Student Portal)**  
  → Badge styling is missing on the Candidate Home page.

<h2 style="background-color: #fff3cd; padding: 5px; border-radius: 4px;">Medium Priority: Mostly Usability Improvements</h2>

*These are not blockers but would significantly enhance the overall user experience.*

- **No Course Name in TA Request Log**  
  → Include course name in the TA Request Log for clarity.

- **Sort Courses (Coordinator Portal)**  
  → Allow sorting (alphabetically, by semester, etc.) for better usability.

- **Divide Build Profile into Sections**  
  → Each section should have its own "Save" functionality for better user experience and data safety.

- **CSV Upload on Signup (Transcript)**  
  → Allow users to upload their transcript during signup, restricting the file type to PDF only (disable CSV and other formats).

- **Should Be Able to View Password When Typing**  
  → Add a “show/hide password” toggle on password input fields.

- **Add Offers Page (Student Portal)**  
  → Create a dedicated page for students to view TA offers (rather than cluttering application status).

- **Add “Add” Button on Skill Input (Instructor Portal)**  
  → Allow instructors to input skill requests and click an "Add" button to submit them.

<h2 style="background-color: #fff7e6; padding: 5px; border-radius: 4px;">Low Priority: Potentially Deprecated Features</h2>

*These items are either not critical or may be removed, as the requirements they support are no longer in use (except logout UI suggestion).*

- **Move Logout Button Lower**  
  → Rearrange layout/UI to move the logout button to a less prominent position.

- **GPA Can Be 0 (Instructor Portal)**  
  → Ensure that a GPA value of 0 is valid and does not trigger validation errors.

- **TA History Column (Instructor Portal)**  
  → Add a separate column to show if the student has TA’d before to assist in evaluation.

- **Cap Number of TAs (Instructor Page)**  
  → Add an enforceable cap on the number of TAs per course in the instructor view.