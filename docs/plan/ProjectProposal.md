# Project Proposal for TA Allocation System

**Team Number:** 7

**Team Members:** 

- Aaditya Golash - 42740209
   - I’m a 5th-year Computer Science major with a Management minor. I’ve done my Co-op in IT support roles at UBCO and have built a few full-stack projects in Python, SQL, and JavaScript. Outside of school, I like going to the gym, cooking, swimming, and spending time with friends.
- Gabriel Matuoca - 98125438
  - I am a Computer Science student going into my 5th year, with a Data Science Minor. Outside of school I enjoy weightlifting and playing chess. 
- Jessica Goel - 41224841
   - I’m a 4th year Computer Science student with a strong interest in technology both inside and outside the classroom. In my free time, I enjoy playing and exploring different types of video games and sports. I'm eager to expand my knowledge of programming languages and continue building skills that will strengthen my resume and prepare me for a career in tech.I am also a part of a few dance clubs as well.
- Joshua Ward - 55543599
  - I am a fourth year student in Computer Science with interests in a lot of other academic fields, such as earth sciences, anthropology, psychology, and history. I have attained a degree in psychology and have a half-finished degree in music. My other interests include outdoor activies, reading, video and tabletop gaming, and painting miniatures.
- Joy Umejiego - 81265373
  - I'm a 4th-year Computer Science student with hopes of becoming a nurse someday in the future. Outside of coding, I enjoy cooking, playing games, and catching up with friends.
- Sammie Scully - 40575060
  - I have just finished my 3rd year of my Compsci Degree with Economics Minor. I have 2 cats named Spooky and Salem who I love very much. Outside of school I like crafting and going outside. 

## Overview:

### Project purpose or justification (UVP)

What is the purpose of this software? What problem does it solve? What is the unique value proposition? Why is your solution better than others?

We are creating a web application to help the Computer Science department manage how TAs (Teaching Assistants) are assigned to courses. The current system is inefficient—students must reapply every year, even if they have previously worked as TAs. Additionally, students have no visibility into the application process, and notifications about course assignments often come too close to the start of the semester. For students who rely on this part-time work for income, the uncertainty can be stressful and make it difficult to plan ahead.

The system is both inefficient and lacking in transparency, leaving students unaware of their application status throughout the process.

#### The system will act as 
- An application portal for students
- An assignment viewing platform for TAs
- A matching and notification system for both TAs and instructors
- A communication platform between instructors and their TAs
- A requirements-gathering tool for instructors to specify what they need in a potential TA

#### What Makes Our App Different (and Better)?
The main improvement is centralization. Our application combines all parts of the TA management workflow into a single platform. From applying to being assigned to a course, receiving tasks, and communicating with instructors—everything happens in one place.

Once a TA is registered in the system, they won't need to reapply from scratch in future semesters. Their previous information and assignments are retained, streamlining future applications.

This also allows TAs to track their application status in real-time, helping them better plan their schedules and work commitments.

The application will also allow instructors to clearly define the qualifications they require in a TA, making the assignment process more effective for administrators. It ensures all parties—students, instructors, and admins-are aligned regarding expectations and capabilities.

Instructors can also view past interactions with TAs, making it easier to rehire someone they found effective or avoid reassigning a TA they were dissatisfied with.

Overall, our system is more efficient and transparent. It reduces the need for back-and-forth emails and repetitive yearly applications. All participants benefit from a smoother, more organized process.

### High-level project description and boundaries

Describe your MVP in a few statements and identify the boundaries of the system. 

The MVP (Minimum Viable Product) is a system to manage TA applications and assignments more efficiently.

TAs can create an account, apply to courses, track their application status, and accept or decline offers.

Instructors can submit TA requests for their courses and approve or decline assigned TAs.

Admins can manage user accounts and assign TAs to courses.

### Included Capabilities
#### TA's
TA's will be able to
- Create, log in, and log out of their accounts
- Apply for a TA position
- Accept or decline their assigned course
- View other TAs assigned to the same course
- Modify or delete their application
- Receive email notifications when assigned new tasks

#### Instructors
Instructors will
- Have their accounts created by the admin team
- Be able to log in and out of their accounts
- Fill out TA request forms for each class, specifying needs such as:  
   - Year standing  
   - GPA  
   - Prior TA experience  
   - Required completed courses  
   - Number of TAs needed 
- Approve or decline a TA assigned to them
- Assign, modify, and delete tasks for their TAs

#### Admins
Admins will be able to
- Create, modify, and remove accounts for both TAs and instructors
- Assign or remove TAs from courses

#### Boundaries 
The system will be a communication and application platform. The application will not:
-Automatically assign TAs to courses
-Check for scheduling conflicts
-Include an internal messaging system
-Track task completion or performance
-Provide analytics or reporting tools for admins

### Measurable project objectives and related success criteria (scope of project)

<!-- Make sure to use simple but precise statement of goals for the project that will be included when it the project is completed.  Rememeber that goals must be clear and measurable and **SMART**.  It should be clearly understood what success means to the project and how the success will be measured (as a high level, what is success?).  -->

**Project Scope Description**  
The primary objective of this project is to design, develop, and deploy a centralized TA Allocation and Management System for the CMPS department at UBCO by the end of the current academic term. The system will streamline the TA application, allocation, and management process for students, instructors, and administrators.

**In-Scope Features:**

- Web-based TA application and management workflows
- Authentication and role-based access for students, instructors, and administrators
- Resume uploads and feedback system
- Reporting and PDF exports
- Email and/or system notifications
- Local deployment via Docker

**Out-of-Scope Features:**

- Multi-language support
- Mobile app version
- Integration with UBC’s CWL


| **Project Objective** | **Success Criteria** |
|------------------------|----------------------|
| **1. Develop and deploy a web-based TA Allocation and Management System**<br>- Students can submit applications for TA positions.<br>- Instructors can view applicants and request preferred candidates.<br>- Administrators can assign and manage TAs. | - System is fully functional and accessible via a local host environment.<br>- At least 95% of the functionality listed in functional requirements is implemented and tested.<br>- All three user roles can log in and complete their core tasks without errors.<br>- User acceptance testing (UAT) conducted with at least 3 representatives from each user group yields ≥ 85% satisfaction rate. |
| **2. Ensure that all user roles and workflows are properly implemented and secure**<br>- Authentication and authorization enforced according to user roles. | - No unauthorized access during security testing.<br>- All core user roles and permission levels function correctly in 100% of test cases. |
| **3. Improve the efficiency of TA allocation compared to the current manual process**<br>- Automate application intake, request review, and assignment processes to eliminate repetitive manual tasks that often cause delays. | - Administrative time spent on TA allocation is reduced by at least 40%, verified through post-deployment survey or time comparison.<br>- Error rate in assignment decisions (e.g. missing/incomplete applications or double-booked assignments) is reduced to near 0%. |
| **4. Deliver comprehensive project documentation**<br>- Include system architecture, user manuals, and deployment instructions. | - All documentation submitted by the project deadline: **August 8th, 2025**.<br>- At least one non-developer stakeholder can successfully perform a test deployment or user task using the documentation. |


## Users, Usage Scenarios and High Level Requirements 

### Users Groups:
For our project there are 3 user types:
- TA's (Teaching Assistants)
- Instructors
- Admins

TA (Teaching Assistant) – Alex, a Returning TA
Goals:
- Apply quickly without re-filling the same info every term
- See what course(s) they’ve been assigned to
- Accept or decline offers
- Communicate with instructors and other TAs
- Track tasks and responsibilities
- Be notified of changes or new assignments

Frustrations with current system:
- Reapplying every year from scratch
- No idea what’s happening with their application
- No centralized place for info/tasks

Instructor – Dr. Fazackerly
Goals:
- Request TAs for each course with clear preferences (e.g., GPA, experience)
- Approve or reject assigned TAs
- Communicate with TAs
- Assign and manage tasks like marking or labs
- Review or give feedback on TA performance

Frustrations with current system:
- Needs to email back and forth with admins
- No visibility on who has been assigned
- Difficult to manage multiple TAs across courses

Admin/Coordinator – Jacob, the TA Coordinator
Goals:
- Manage TA and instructor accounts
- Assign TAs based on requests
- Track which courses still need coverage
- Ensure fair and accurate allocations
- Access historical data (eventually)

Frustrations with current system:
- Too many emails
- Unclear needs from instructors
- Repetitive data entry

### Capabilities beyond MVP

#### TA's
- communicate with the instructor
- message the other TA's of the course
- mark the assigned tasks as completed
- have a dedicated notification/communication platform
- track the progress of their application
- change username, email or password
- Delete their account

#### Instructors
The higher level goals of Instructors are to be able:
- message their TA's
- review their TA

#### Admins
The higher level goals of Admins are to be able:
- have site analytics, historical dashboard and reporting tools


### Envisioned Usage
<!-- What can the user do with your software? If there are multiple user groups, explain it from each of their perspectives. These are what we called *user scenarios* back in COSC 341. Use subsections if needed to make things more clear. Make sure you tell a full story about how the user will use your software. An MVP is a minimal and viable, so don’t go overboard with making things fancy (to claim you’ll put in a ton of extra features and not deliver in the end), and don’t focus solely on one part of your software so that the main purpose isn’t achievable. Scope wisely.  Don't forget about journey lines to describe the user scenarios.   -->

Each group has specific goals and tasks that our system will support. Below are user scenarios for each group that illustrate typical journeys through the software.

---

### 1. Department Administrators
They want a centralized system to allocate TAs and monitor application progress efficiently which reduces manual work, avoids errors, and ensures fair placements.
---
#### Scenario 1: Allocating TAs to Courses Before the Term Starts

**Journey Line:**

- **Login and Dashboard Overview**  
  The administrator logs into the system and is presented with a dashboard showing course listings, TA availability, and application statuses.

- **Review TA Applications**  
  They navigate to the TA Applications section to review submitted forms. TAs have already specified their course preferences, qualifications, and availability.

- **View Instructor Requests**  
  The administrator accesses requests submitted by instructors outlining their course needs (e.g. number of TAs, required skill sets).

- **Assign TAs to Courses**  
  The admin manually reviews applications and course requirements, then assigns TAs to courses using the system’s assignment interface.

- **Confirm and Notify**  
  Once finalized, the system sends automated notifications to assigned TAs and instructors.

#### Scenario 2: Monitoring Allocation Progress During the Application Period

**Journey Line:**
- **Monitor Course Coverage:** Admin uses the dashboard to track how many TA positions per course have been requested, filled, or remain unfilled.  

- **View Unmatched Applications:** Admin checks for students who applied but haven’t yet been matched, for possible reallocation. 

- **Adjust Application Timeline:** If needed, the admin extends or shortens the application period via the admin settings.  

- **Generate Reports:** Admin downloads a report of current allocation progress for departmental review.

---

### 2. Instructors
They want an easy way to request TAs, review assignments which secures qualified support and maintains smooth course delivery.
---
#### Scenario 1: Requesting TA Support

**Journey Line:**

- **Submit TA Request Form**  
  The instructor logs in and fills out a request form for each course they are teaching. They specify the number of TAs needed, preferred qualifications, and estimated hours.

- **Review Allocated TAs**  
  Once the admin finalizes assignments, the instructor sees which TAs have been assigned and can review their qualifications.

- **Submit Feedback**  
  At the end of the term, instructors can submit performance feedback for each TA, stored for future allocation considerations.

#### Scenario 2: Mid-Term TA Change or Reassignment

**Journey Line:**
- **Request Change:** If a TA withdraws or becomes unavailable, the instructor notifies the admin and optionally submits a request for a replacement.  

- **Review Updated Assignment:** Once the admin reassigns a new TA, the instructor is notified and can review the new TA’s profile. 

- **Provide Interim Feedback:** The instructor submits early feedback for the departing TA for recordkeeping purposes.

---

### 3. Students (TAs)
They want a clear, accessible platform to apply for TA positions and manage their applications so that they can be fairly and stay informed throughout the process.
---
#### Scenario 1: Applying for a TA Position

**Journey Line:**

- **Submit Application**  
  The TA logs in and fills out and submits an application form including their academic background, course preferences, availability, and previous TA experience.

- **Track Application Status**  
  They can check their dashboard to see the status of their application and get notified once assignments are made.

- **Review Assignment Details**  
  Upon being assigned to a course, the TA can see information about the course, the instructor, and their expected hours.

#### Scenario 2: Updating Profile and Preferences

**Journey Line:**
- **Edit Profile Information:** The student logs in to update contact info, skills, or availability due to schedule changes.  

- **Upload Updated Resume:** They replace their previous resume with a new one if they've gained additional experience.  

- **Modify Application:** Before the deadline, the student edits or withdraws one or more of their applications to reflect updated interests.
  
- **Accept/Decline Offer:** Upon assignment, the student can accept or decline the position based on new availability.


### Requirements:
In the requirements section, make sure to clearly define/describe the **functional** requirements (what the system will do), **non-functional** requirements (performane/development), **user requirements (what the users will be able to do with the system and **technical** requirements.  These requirements will be used to develop the detailed uses in the design and form your feature list.
#### Functional Requirements:
<!--
- Describe the characteristics of the final deliverable in ordinary non-technical language
- Should be understandable to the customers
- Functional requirements are what you want the deliverable to do
-->
The following functional requirements define the expected behaviors and features of the TA Allocation and Management System. These are structured to align with our project’s goals, timelines, and user needs.

1. **User Management**
   - The software must support login and user based access for students, instructors, and TA coordinators (admin users).
   - The software must provide secure authentication.
   - Admins must be able to create, deactivate, or edit user accounts.
   - Students must be able to register for an account and update their profile.
   - Instructors must be able to log in and view their courses and TAs.
   - Students must be able to log in and view present and past assignments.
   - Users will be able to reset and forget password as well.

2. **Student Profile/Application**
   - Students must be able to create and manage a profile including name, student ID, contact info, skills, and availability.
   - Students must be able to upload resumes (PDF, max 5MB) with error messaging for invalid submissions.
   - Students must be able to view available courses.
   - Students must be able to apply to eligible courses.
   - Students may edit or delete their applications
   - Students are able to decline or accept their matched TA positions.
   - The application form must validate required fields before submission.
   - Students must be able to view their submitted applications and assigned courses.
  
3. **TA Requests**
   - Instructors must be able to fill out a TA request form for each course they are teaching.
   - Instructors may edit or delete their requests for TA's
   - The TA request form must allow the input of number of TAs, preferred qualifications, expected workload, and misc. notes.
   - Instructors must be able to view a summary of all requests and their status.

4. **TA Allocation**
   - TA coordinators must be able to view all submitted student applications in a table.
   - TA coordinators must be able to view TA request summaries per course, including unfilled and filled assignments.
   - TA coordinators must be able to assign TAs to courses.
   - The system must record and display previous TA allocations per course, this stays until the student graduates.
   - TA coordinators must be able to update or override assignments at any time.

5. **TA Feedback**
   - TA coordinators and instructors must be able to enter performance feedback for assigned TAs.
   - Students must be able to view feedback from previous terms.
   - TA coordinators must be able to export TA history and feedback data as PDF reports.
  
6. **Reporting**
   - The system must include dashboards for each user role with relevant summaries.
      - TA's could see their assigned tasks
      - Instructors could see tasks that have yet to be assigned or if assignments have been completed
   - The system must allow export of TA requests and allocations.
   - TA coordinators must be able to generate allocation statistics filtered by term, course, and instructor.

7. **Notifications**
   - Students must receive email or system notifications (depending on MVP completion) when assigned or re-assigned/moved to a course and when application status changes.
   - Instructors must receive a email once TAs are assigned to their courses.
   - TA coordinators must receive emails if courses have unfilled TA requests near deadlines.

8. **Administrative Permissions**
   - Admins must be able to configure term dates, deadlines, and TA hours per student.
   - The system must allow enabling or disabling application periods.
   - All system operations related to allocation, applications, and feedback must be have logs visible to admins.


#### Non-functional Requirements:
<!--  Specify criteria that can be used to judge the final product or service that your project delivers
- List restrictions or constraints to be placed on the deliverable and how to build it; remember that this is intended to restrict the number of solutions that will meet a set of requirements.-->
The following non-functional requirements describe quality attributes and system constraints that must be satisfied to meet the goals of the TA Allocation and Management System. These requirements are scoped based on our team structure and project timeline, and cover key aspects such as performance, accessibility, security, and maintainability.

1. **Performance**
   - The system must respond to major user interactions (e.g., logins, form submissions, navigation) in under 2 seconds.
   - CSV export and reporting operations must complete in under 3 seconds.
   - The system must support up to 100 concurrent users without noticeable degradation in performance.
   - The system must be able to handle **up to 500 TA applications per term**, with scalable data handling for filtering, sorting, and reporting without delays.
   - The system must support **bulk assignment actions** (e.g., assigning TAs to courses in batches of 10–20) with server-side processing time not exceeding **3 seconds** per request.
   - Resume uploads (PDF, max 5MB) must complete within **5 seconds** under normal network conditions.
   - Filtering and paginating large lists (e.g., TA applicants or courses) must be optimized for server-side performance and complete within **1.5 seconds**.


2. **Reliability and Availability**
   - The system must maintain ≥99% uptime during the final two weeks of the project (July 25 to August 8), as measured by manual status logging and user testing reports. Uptime will be defined as the percentage of scheduled demo/test time (during meetings, peer testing, and client presentations) when the system remains fully accessible and responsive.

   - Input errors or failed requests must be handled gracefully without application crashes or data loss.

3. **Maintainability and Deployment**
   - All services must be containerized and deployable using Docker Compose with a single command.
   - The codebase must follow a modular structure with documentation and clear separation of concerns.
   - All configuration should use `.env` files or similar mechanisms and be excluded from version control.

4. **Testing and Continuous Integration**
   - Automated unit tests must cover core backend logic, with at least 50% test coverage achieved by **July 4th (MVP Mini-Presentation milestone)**.
   - A manual testing checklist must be maintained and completed before each milestone starting June 13th.
   - GitHub Actions must run lint and test workflows automatically on every pull request to enforce consistent code quality and catch issues early.


5. **Security and Privacy**
   - Role-based access control must be enforced for students, instructors, and admins.
   - Input validation must be implemented on both the frontend and backend.
   - The system must not collect or store sensitive personal data such as SIN, GPA, or addresses.
   - If CWL login and Duo 2FA are managed externally, the system must include documentation indicating integration points.
   - If resumes are uploaded, an **optional redaction feature** must allow users to blur or suppress sensitive information (e.g., name, address, gender, race, religion) to reduce bias. This must be toggleable and clearly communicated.

6. **Accessibility and Inclusivity**
   - The UI must support light and dark mode based on user toggle or system settings.
   - All components must meet WCAG 2.1 AA contrast standards.
   - All inputs, buttons, and navigation elements must be fully operable by keyboard.
   - Alt text must be provided for all non-decorative images and icons.
   - Semantic HTML and ARIA labels must be used to ensure screen reader support.
   - The system must support localization and allow for adding multiple languages. English is required at launch.
   - Accessibility compliance must be evaluated using **Google Lighthouse** and manual keyboard navigation testing. A minimum score of **90/100 on Lighthouse accessibility audits** must be achieved for all core pages (e.g., login, dashboard, application forms) by the **milestone on July 4th**.


7. **Usability**
   - Instructors must be able to complete a TA request form in under 5 minutes without training.
   - All forms must include helper text or tooltips to improve user understanding.
   - UI elements must follow a consistent design system across the entire application.

8. **Extensibility**
   - The database schema must support adding new departments, user roles, or course types without significant refactoring.
   - Export formats (e.g., CSV) must follow department reporting standards for compatibility.

9. **Optional Stretch Goals**
   - If time permits, a local LLM (e.g., llama.cpp) may be integrated to enhance resume redaction or internal search functionality.
   - LLM functionality must run entirely offline, operate within ≤16GB RAM, and not require a GPU.
   - Integration must use RESTful APIs to ensure modularity with existing frontend and backend components.
   - LLM features will only be considered if all core features (TA applications, instructor requests, assignment logic, role-based access, and CSV export) are completed and peer-tested by **The week of July 11th (Peer Testing Milestone)**.

#### User Requirements:

## 1. Department Administrators

### 1.1 TA Allocation Management
- Assign TAs to courses manually via drag-and-drop interface
- Override assignments due to conflicts or withdrawals
- View real-time dashboards of filled/unfilled TA positions

### 1.2 Monitoring & Compliance
- Track allocation progress with visual indicators (e.g., progress bars)
- Generate FIPPA-compliant reports (PDF/CSV) for audits
- Extend/shorten application periods via admin settings

### 1.3 System Configuration
- Configure term dates, deadlines, and TA hour limits
- Audit user activity logs for security compliance

## 2. Instructors

### 2.1 TA Requests
- Submit TA requests with required qualifications and availability
- Edit/delete pending requests before admin review

### 2.2 Assignment Oversight
- Review assigned TA profiles (skills, past feedback)
- Request mid-term reassignments via system alerts

### 2.3 Feedback & Reporting
- Submit end-of-term or interim TA performance feedback
- Export course-specific TA workload summaries

## 3. Students (TAs)

### 3.1 Application Management
- Apply to multiple courses with priority rankings
- Edit/withdraw applications before deadlines

### 3.2 Profile & Assignment Handling
- Update availability/skills mid-term
- Accept/decline assignments via one-click confirmation

### 3.3 Transparency & Support
- View assignment history and feedback across terms
- Export application/assignment records as PDF

## 4. Shared Requirements

### 4.1 Accessibility
- Navigate core workflows using keyboard-only input
- Toggle high-contrast/dark modes for readability

### 4.2 Notifications
- Receive email alerts for assignment changes
- Get deadline warnings (48hr/24hr reminders)

### 4.3 Error Recovery
- Recover draft applications/forms after timeout
- View clear error messages for invalid submissions

## 5. Edge Case Handling

| **Scenario**             | **User Requirement**            | **System Response**                                      |
|--------------------------|----------------------------------|-----------------------------------------------------------|
| Late TA Application      | Student submits post-deadline   | Block submission; suggest contacting admin               |
| Over-Requested TAs       | Instructor exceeds quota        | Flag invalid entry; show approved limits                 |
| TA Dropout Mid-Term      | Admin needs replacement         | Prioritize unmatched applicants by skills                |


## 6. Technical Design Links

| **User Requirement**             | **Technical Implementation**                    |
|----------------------------------|--------------------------------------------------|
| Drag-and-drop TA assignment      | AG Grid (Frontend) + Flask API (Backend)         |
| Real-time dashboards             | Chart.js visualizations + MySQL triggers        |
| Automated notifications          | SendGrid SMTP integration                        |



#### Technical Requirements:
The following technical requirements outline the key tools and technologies selected for implementing each major component of the TA Allocation and Management System. Each tool was chosen based on its suitability for ensuring system performance, security, and maintainability.
  
| Category         | Tools/Tech                                |
|------------------|--------------------------------------------|
| Auth             | bcrypt,         JWT            |
| Backend          | Flask, RESTful API, validation, file I/O          |
| Frontend         | React, AG Grid, Chart.js        |
| Storage          | MySQL (DB), Filesystem (resumes)          |
| Deployment       | Docker, Docker Compose           |
| PDF Generation   | PDFKit                         |
| Email            | SMTP (SendGrid)                            |
| Security         | RBAC, audit logs, secure endpoints         |

## Tech Stack
<!-- Identify the “tech stack” you are using. This includes the technology the user is using to interact with your software (e.g., a web browser, an iPhone, any smartphone, etc.), the technology required to build the interface of your software, the technology required to handle the logic of your software (which may be part of the same framework as the technology for the interface), the technology required to handle any data storage, and the programming language(s) involved. You may also need to use an established API, in which case, say what that is. (Please don’t attempt to build your API in this course as you will need years of development experience to do it right.) You can explain your choices in a paragraph, in a list of bullet points, or a table. Just make sure you identify the full tech stack. For each choice you make, provide a short justification based on the current trends in the industry. For example, don’t choose an outdated technology because you learned it in a course. Also, don’t choose a technology because one of the team members knows it well. You need to make choices that are good for the project and that meet the client’s needs, otherwise, you will be asked to change those choices. Consider risk analysis. -->

### User Interface (Frontend)
- **Technology**: Web browser (Chrome, Firefox, Edge, Safari)  
  Chosen to ensure cross-platform compatibility and accessibility for users on any modern device.

- **Framework**: React.js  
  Selected for its component-based architecture, high performance, and broad community support.

- **Styling**: Tailwind CSS  
  Enables rapid UI development with utility-first classes and responsive design out of the box.

- **Language**: TypeScript  
  The standard language for frontend web development, supported by React and all major browsers.

### Application Logic (Backend)
- **Framework**: Flask (Python)  
  Chosen for its simplicity and flexibility in building lightweight RESTful APIs.

- **Architecture**: RESTful API  
  Provides a clear and scalable interface for frontend-backend communication using HTTP methods.

- **Security**: Input validation, file I/O handling  
  Ensures user input integrity and safe management of uploaded resumes and other files.

### Database (Data Storage)
- **Database**: MySQL  
  Selected for its reliability, strong support for relational data, and ability to handle multi-user access efficiently.

### Authentication & Security
- **Authentication**: bcrypt (for password hashing), JWT (for session management)  
  bcrypt ensures secure password storage, while JWT allows stateless and scalable authentication.

- **Security**: Role-Based Access Control (RBAC), secure API endpoints, audit logs  
  Implements granular access control, secure data handling, and accountability through activity tracking.

### APIs & Integrations
- **Email Notifications**: SendGrid (via SMTP)  
  Chosen for its robust infrastructure and ability to deliver transactional emails reliably at scale.

- **PDF Generation**: PDFKit (for generating TA reports)  
  Used to dynamically create professional-quality PDF documents directly from backend logic.

### Hosting & Deployment

- **Containerization**: Docker, Docker Compose  
  All parts of the application (frontend, backend, database) are containerized using Docker, ensuring consistent environments and easy orchestration across development and deployment.

- **Frontend Hosting**: Docker container on local or institutional server  
  The React frontend runs in a Docker container hosted on a designated server, simplifying deployment and ensuring compatibility across environments.

- **Backend Hosting**: Docker container on the same server  
  The Flask backend is also hosted in a Docker container on the same machine as the frontend, enabling straightforward integration and communication between services.

- **Database Hosting**: MySQL running in a Docker container  
  The MySQL database is containerized to allow isolated, reproducible, and portable data storage with minimal setup across machines.

### Version Control & Collaboration
- **Platform**: GitHub (for version control, issue tracking, collaboration)  
  Provides a centralized, collaborative environment with version history, issue tracking, and code reviews.

### Development Tools
- **Code Editor**: Visual Studio Code  
  Chosen for its rich ecosystem, ease of use, and powerful extensions for both frontend and backend work.

- **Package Manager**: npm or yarn (for frontend)  
  Facilitates efficient management of project dependencies and scripts for React applications.

- **Testing Tools**: Jest (frontend/unit testing), Postman (API testing)  
  Used to ensure code quality and API correctness through automated and manual test workflows.

## High-Level Risks

### 1. Technical Implementation
- **Frontend-Backend Integration Complexity**  
  **Impact:** High | **Likelihood:** Medium  
  *Mitigation:*  
  - Finalize API contracts by June 10th   
  *Contingency:* Simplify data models temporarily

- **SQLite Performance with 500+ Applications**  
  **Impact:** Medium | **Likelihood:** Low  
  *Mitigation:*  
  - Index optimization for common queries  
  - Batch processing for bulk operations  
  *Contingency:* Migrate to PostgreSQL if needed

### 2. Team Coordination
- **Skill Gaps in React/Flask**  
  **Impact:** High | **Likelihood:** Medium  
  *Mitigation:*  
  - Weekly peer programming sessions   
  *Contingency:* Reassign features based on mid-June skill audit

### 3. Stakeholder Engagement
- **Delayed Client Feedback**  
  **Impact:** Medium | **Likelihood:** High  
  *Mitigation:*  
  - Submit demo previews 72hrs before milestones   
  *Contingency:* Proceed with team-approved changes

### 4. Compliance & Accessibility
- **WCAG 2.1 AA Audit Failures**  
  **Impact:** High | **Likelihood:** Medium  
  *Mitigation:*  
  - Lighthouse CI integration by June 17th  
  - Screen reader testing sprint
  *Contingency:* Implement temporary accessibility overlay

- **FIPPA Data Exposure Risk**  
  **Impact:** Critical | **Likelihood:** Low  
  *Mitigation:*  
  - Automated PII redaction scripts  
  - Weekly security reviews starting June 10th  
  *Contingency:* Immediate database sanitization protocol

### 5. Deployment & Maintenance
- **Cross-Browser Compatibility Issues**  
  **Impact:** Medium | **Likelihood:** High  
  *Mitigation:*  
  - BrowserStack testing for Chrome/Firefox/Edge  
  - Progressive enhancement approach  
  *Contingency:* Graceful degradation for unsupported browsers


### Risk Prioritization
| Risk Level | Criteria | Example Risks |
|------------|----------|---------------|
| **Critical** | High Impact + Medium+ Likelihood | FIPPA violations, Core feature failures |
| **High** | Medium Impact + High Likelihood | Client feedback delays, Major UI breaks |
| **Medium** | Low Impact + High Likelihood | Minor styling inconsistencies |
| **Low** | Low Impact + Low Likelihood | Edge case form validation issues |

### Risk Management Strategy

1. **Buffer Allocation**  
   - Reserve 15% of timeline (July 29-Aug 5) for mitigation
2. **Capstone-Specific Protocols**  
   - Escalate blockers to course staff after 48hrs unresolved

## Assumptions and Constraints

### Assumptions
1. **User Access & Infrastructure**  
   - All users (students, instructors, admins) have consistent internet access and modern web browsers (Chrome/Firefox/Edge). 
   - UBC’s CMPS department will provide course listings and TA eligibility criteria for integration.

2. **Stakeholder Cooperation**  
   - Instructors will respond to TA assignment requests within 48 hours during testing.
   - Admins will manually resolve scheduling conflicts (no auto-assignment).  

3. **Technical Requirements**  
   - Docker will be available for local deployment on all team members’ machines.
   - Python 3.10+ and Node.js 18+ will be supported across development environments.
     
4. **Data & Security**  
   - Sensitive data (e.g., student IDs) will be anonymized during testing.
   - Basic authentication (JWT/bcrypt) will satisfy security requirements for the MVP.
     
5. **User Behavior**  
   - Students will provide accurate availability information.
   - Instructors will submit TA requests at least 2 weeks before term start.

6. **Client Interaction**  
   - Client feedback will be provided *asynchronously* via GitHub Issues/MR comments.  
   - Formal client participation limited to milestone demos (July 4th & August 8th).  
     
### Constraints
1. **Time**  
   - All features must be delivered by August 8th, with no deadline extensions.
   - Peer testing (July 11) cannot exceed 10 hours per team member.
     
2. **Technical**  
   - No integration with UBC’s CWL authentication system.  
   - SQLite will be used instead of cloud databases due to deployment complexity.

3. **Scope**  
   - Mobile responsiveness will be limited to desktop/laptop views only.
   - No auto-assignment algorithms – all matches require manual admin approval.

4. **Legal**  
   - Must comply with FIPPA for handling student data (resumes excluded from MVP).
   - No storage of GPA or academic records beyond course eligibility checks.

5. **Resource**  
   - Team size fixed at 7 members with varying skill levels. 
   - Maximum 20 hours/week per member due to summer course load.

6.**Accessibility**  
   - WCAG 2.1 AA compliance prioritized for core pages:  
     - Login/registration  
     - TA application forms  
     - Admin dashboard  
   - Advanced features (dark mode, keyboard navigation improvements) marked as stretch goals.  

## Summary milestone schedule

Identify the major milestones in your solution and align them to the course timeline. In particular, what will you have ready to present and/or submit for the following deadlines? List the anticipated features you will have for each milestone, and we will help you scope things out in advance and along the way. Use the table below and just fill in the appropriate text to describe what you expect to submit for each deliverable. Use the placeholder text in there to guide you on the expected length of the deliverable descriptions. You may also use bullet points to clearly identify the features associated with each milestone (which means your table will be lengthier, but that’s okay).  The dates are correct for the milestones.  - Scott

|  Milestone  | Deliverable |
| :-------------: | ------------- |
| May 27th  | Project Plan Submission |
| June 3rd  | Design Submission: Same type of description here. Aim to have a design of the project and the system architecture planned out. Use cases need to be fully developed.  The general user interface design needs to be implemented by this point (mock-ups). This includes having a consistent layout, color scheme, text fonts, etc., and showing how the user will interact with the system should be demonstrated. |
| June 6th  |  A short video presenation decribing the design for the project.  This will be reviewed and the team will receive feedback. |
| June 13th  | Mini-Presentations: A short description of the parts of the envisioned usage you plan to deliver for this milestone. Should not require additional explanation beyond what was already in your envisioned usage. This description should only be a few lines of text long.  This will be presented in the weekly team meeting. Remember that features also need to be tested.  |
| July 4th  | MVP Mini-Presentations: A short description of the parts of the envisioned usage you plan to deliver for this milestone. Should not require additional explanation beyond what was already in your envisioned usage. This description should only be a few lines of text long. Feature set #1 will be completed by this milestone.  Remember that features also need to be tested. Clients will be invited to presentations.|
| July 11th  | Peer testing and feedback: Aim to have an additional features implemented and tested by team member. As the software gets bigger, you will need to be more careful about planning your time for code reviews, integration, and regression testing. |
| July 25th  | Test-O-Rama: Full scale system and user testing with everyone |
| August 8th  |  Final project submission and group presentions - Feature set #2: Details to follow |

## Teamwork Planning and Anticipated Hurdles
Based on the teamwork icebreaker survey, talk about the different types of work involved in a software development project. Start thinking about what you are good at as a way to get to know your teammates better. At the same time, know your limits so you can identify which areas you need to learn more about. These will be different for everyone. But in the end, you all have strengths and you all have areas where you can improve. Think about what those are, and think about how you can contribute to the team project. Nobody is expected to know everything, and you will be expected to learn (just some things, not everything).
Use the table below to help line up everyone’s strengths and areas of improvement together. The table should give the reader some context and explanation about the values in your table. - Scott

For **experience** provide a description of a previous project that would be similar to the technical difficulty of this project’s proposal.  None, if nothing
For **good At**, list of skills relevant to the project that you think you are good at and can contribute to the project.  These could be soft skills, such as communication, planning, project management, and presentation.  Consider different aspects: design, coding, testing, and documentation. It is not just about the code.  You can be good at multiple things. List them all! It doesn’t mean you have to do it all.  Don’t ever leave this blank! Everyone is good at something! - Scott

Tasks are to be assigned by group consensus. Members of the team are **not** to self-assign tasks without discussing it with the group. This will ensure that members of the team are working on aspects they enjoy, working in areas they understand and everyone has equal oppourtunity to being assigned specific work. Task assignments will be done in group meetings, disputes handled by rps. - Sammie


|  Category  | Aaditya | Gabriel | Jessica | Joshua | Joy MH | Joy U | Sammie | 
|------------|---------|---------|---------|--------|--------|--------|---------|
|  **Experience**  | I have worked on a few full-stack academic and personal projects using Python, SQL, JavaScript, and React. In my previous co-op as a Student Support Analyst at UBCO IT, I worked on internal ticketing systems and contributed to technical documentation and UI testing. This gave me familiarity with systems like CWL, DUO, and MFA. I’ve also developed Java desktop applications and completed several integrations with APIs and databases. | I have experience developing web applications in both personal and academic projects. I am most familiar with Java, Javascript, HTML/CSS, SQL and React, with limited Python experience. | I have experience developing web applications through academic and personal projects. I’ve worked as a full-stack developer on projects like the Medico Learning App and The Immigration Hub, using technologies such as HTML, CSS, JavaScript, TypeScript, React and some backend tools. I’ve also contributed to Python-based and data-focused projects like an escape room simulation and language model analysis. | I have developed a few web applications for school projects, including a weather app for 310 and a blog page for 360. I also have game dev experience and UI/UX experience working on a project for 341. The languages and tools I am most comfortable with are Java, HTML, PHP, and C#, and CSS and I have a bit of experience working with Python and JavaScript. |  | I have experience developing web applications through academic and personal projects, using tools like Python, Java, REST APIs, and a bit of JavaScript and React. | I have some experience with website development from 310 and 360. In my 310 I used a framework and with 360 we did not. This, along with other projects, gave me experience with HTML, CSS, a small amount of JS, Python, SQL and Java. |
|  **Good At**  | I'm good at backend logic, designing secure database structures, leading presentations, and preparing demo walkthroughs. I’m comfortable with Git/GitHub workflows and enjoy creating visually clear diagrams to explain systems. | I am good at frontend development and design primarily, however I can also develop backend and database solutions. I am fast to pick up new languages and frameworks, and effectively supporting team management. | I’m good at frontend development and UI/UX design, organizing and planning project work, and collaborating effectively in group settings. I have a strong eye for user experience and detail, and I’m comfortable using Git/GitHub for version control. | I am most skilled at database management and backend work on software. I am fairly skilled at navigating Git/GitHub and version control systems and keeping repositories clean and organized. I can pick up new frameworks and languages fairly quickly and enjoy learning as much as I can about them. |  | I'm good at developing practical software solutions, especially on the backend, quickly learning new technologies, and communicating effectively with team members. | My experience/understanding from those courses is frontend and database integration. I also enjoy/am good at planning aspects of projects and organization. |
|  **Expect to learn**  | I want to grow more confident with React and front-end accessibility best practices (e.g., WCAG), sharpen my Docker/devops understanding, and strengthen my skills in project planning and system architecture. I also want to improve at writing clear technical documentation and get more experience with system integration. | I expect to gain more experience in frontend development, as well as improving my database and backend development skills. I also plan to improve my ability to work in large teams. | I expect to deepen my understanding of backend systems and how to integrate them efficiently with frontends. I’d like to gain more experience using full web development frameworks like Django, and improve my technical communication within a development team. I also want to learn more about applying theoretical knowledge in practical, real-world settings. | I expect to learn a lot more about JavaScript and React as well as dockerization, as I have less experience with these. I also expect to expand my knowledge base about web application systems and their implementation. I am also going to work on learning best practices for version control and integration. | Think about different project aspects: design, data security, web security, IDE tools, integration testing, CICD, etc. There will be something. | I expect to continue leveling up my backend skills and learn more about frontend development, especially creating responsive and user-friendly interfaces. | I mostly want to work on fine tuning the skills that I enjoy but am open to learning more about back-end and security. |



Use this opportunity to discuss with your team who **may** do what in the project. Make use of everyone’s skill set and discuss each person’s role and responsibilities by considering how everyone will contribute.  Remember to identify project work (some examples are listed below at the top of the table) and course deliverables (the bottom half of the table). You might want to change the rows depending on what suits your project and team.  Understand that no one person will own a single task.  Recall that this is just an incomplete example.  Please explain how things are assigned in the caption below the table, or put the explanation into a separate paragraph so the reader understands why things are done this way and how to interpret your table.   Please note that this is just an example table and that you will need to complete this in more detail. - Scott


|  Category of Work/Features  | Aaditya | Gabriel | Jessica | Joshua | Joy MH | Joy U | Sammie | 
|-----------------------------|:-------:|:-------:|:-------:|:------:|:------:|:------:|:-------:|
|  **Project Management: Kanban Board Maintenance**  |   | :heavy_check_mark: | :heavy_check_mark: | :heavy_check_mark: |  |  | :heavy_check_mark: |
|  **System Architecture Design**  |  :heavy_check_mark: | :heavy_check_mark: | :heavy_check_mark: | :heavy_check_mark: |  | :heavy_check_mark: |  |
|  **User Interface Design**  | :heavy_check_mark:  |   | :heavy_check_mark: |  |  | :heavy_check_mark: | :heavy_check_mark: |
|  **CSS Development**  |   | :heavy_check_mark: | :heavy_check_mark: | :heavy_check_mark: |  |   | :heavy_check_mark: |
|  **Feature 1**  |   |   |   |   |   |   |   |
|  **Feature 2**  |   |   |   |   |   |   |   |
|  **...**  |   |   |   |   |   |   |   |
|  **...**  |   |   |   |   |   |   |   |
|  **...**  |   |   |   |   |   |   |   |
|  **Integration**  |   |   | :heavy_check_mark: | :heavy_check_mark: |  |  |  |
|  **Testing**  | :heavy_check_mark: |   | :heavy_check_mark: | :heavy_check_mark: |  | :heavy_check_mark: |  |
|  **Database setup**  | :heavy_check_mark: | :heavy_check_mark: | :heavy_check_mark: | :heavy_check_mark: |  | :heavy_check_mark: | :heavy_check_mark: |
|  **Presentation Preparation**  | :heavy_check_mark: | :heavy_check_mark: | :heavy_check_mark: |   |  | :heavy_check_mark: | :heavy_check_mark: |
|  **Design Video Creation**  | :heavy_check_mark: | :heavy_check_mark: |   |   |  |   | :heavy_check_mark: |
|  **Design Video Editing**  |   | :heavy_check_mark: |   | :heavy_check_mark: |  |   | :heavy_check_mark: |
|  **Design Report**  |   |   | :heavy_check_mark: | :heavy_check_mark: |  | :heavy_check_mark: | :heavy_check_mark: |
|  **Final Team Report**  | :heavy_check_mark: | :heavy_check_mark: | :heavy_check_mark: | :heavy_check_mark: | :heavy_check_mark: | :heavy_check_mark: | :heavy_check_mark: |

