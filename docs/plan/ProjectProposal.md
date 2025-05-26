# Project Proposal for TA Allocation System

**Team Number:** 7

**Team Members:** 

- Aaditya Golash - 42740209
- Gabriel Matuoca - 98125438
- Jessica Goel - 41224841
- Joshua Ward - 55543599
- Joy Musiel-Henseleit - 16289167
- Joy Umejiego - 81265373
  - I'm a 4th-year Computer Science student with hopes of becoming a nurse someday in the future. Outside of coding, I enjoy cooking, playing games, and catching up with friends.
- Sammie Scully - 40575060
  - I have just finished my 3rd year of my Compsci Degree with Economics Minor. I have 2 cats named Spooky and Salem who I love very much. Outside of school I like crafting and going outside. 

## Overview:

### Project purpose or justification (UVP)

What is the purpose of this software? What problem does it solve? What is the unique value proposition? Why is your solution better than others?

Lorem ipsum dolor sit amet, consectetuer adipiscing elit. Ut purus elit, vestibulum ut, placerat ac, adipiscing vitae, felis. Curabitur dictum gravida mauris. Nam arcu libero, nonummy eget, consectetuer id, vulputate a, magna. Donec vehicula augue eu neque. Pellentesque habitant morbi tristique senectus et netus et malesuada fames ac turpis egestas. Mauris ut leo. Cras viverra metus rhoncus sem. Nulla et lectus vestibulum urna fringilla ultrices. Phasellus eu tellus sit amet tortor gravida placerat. Integer sapien est, iaculis in, pretium quis, viverra ac, nunc. Praesent eget sem vel leo ultrices bibendum. Aenean faucibus. Morbi dolor nulla, malesuada eu, pulvinar at, mollis ac, nulla. Curabitur auctor semper nulla. Donec varius orci eget risus. Duis nibh mi, congue eu, accumsan eleifend, sagittis quis, diam. Duis eget orci sit amet orci dignissim rutrum.

### High-level project description and boundaries

Describe your MVP in a few statements and identify the boundaries of the system. 

Lorem ipsum dolor sit amet, consectetuer adipiscing elit. Ut purus elit, vestibulum ut, placerat ac, adipiscing vitae, felis. Curabitur dictum gravida mauris. Nam arcu libero, nonummy eget, consectetuer id, vulputate a, magna. Donec vehicula augue eu neque. Pellentesque habitant morbi tristique senectus et netus et malesuada fames ac turpis egestas. Mauris ut leo. Cras viverra metus rhoncus sem. Nulla et lectus vestibulum urna fringilla ultrices. Phasellus eu tellus sit amet tortor gravida placerat. Integer sapien est, iaculis in, pretium quis, viverra ac, nunc. Praesent eget sem vel leo ultrices bibendum. Aenean faucibus. Morbi dolor nulla, malesuada eu, pulvinar at, mollis ac, nulla. Curabitur auctor semper nulla. Donec varius orci eget risus. Duis nibh mi, congue eu, accumsan eleifend, sagittis quis, diam. Duis eget orci sit amet orci dignissim rutrum.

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
Provide a a descriotion of the primary users in the system and when their high-level goals are with the system (Hint: there is more than one group for most projects).  Proto-personas will help to identify user groups and their wants/needs. 

Lorem ipsum dolor sit amet, consectetuer adipiscing elit. Ut purus elit, vestibulum ut, placerat ac, adipiscing vitae, felis. Curabitur dictum gravida mauris. Nam arcu libero, nonummy eget, consectetuer id, vulputate a, magna. Donec vehicula augue eu neque. Pellentesque habitant morbi tristique senectus et netus et malesuada fames ac turpis egestas. Mauris ut leo. Cras viverra metus rhoncus sem. Nulla et lectus vestibulum urna fringilla ultrices. Phasellus eu tellus sit amet tortor gravida placerat. Integer sapien est, iaculis in, pretium quis, viverra ac, nunc. Praesent eget sem vel leo ultrices bibendum. Aenean faucibus. Morbi dolor nulla, malesuada eu, pulvinar at, mollis ac, nulla. Curabitur auctor semper nulla. Donec varius orci eget risus. Duis nibh mi, congue eu, accumsan eleifend, sagittis quis, diam. Duis eget orci sit amet orci dignissim rutrum.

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
- Describe the characteristics of the final deliverable in ordinary non-technical language
- Should be understandable to the customers
- Functional requirements are what you want the deliverable to do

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
- Describes what the user needs to do with the system (links to FR)
- Focus is on the user experience with the system under all scenarios

#### Technical Requirements:
The following technical requirements outline the key tools and technologies selected for implementing each major component of the TA Allocation and Management System. Each tool was chosen based on its suitability for ensuring system performance, security, and maintainability.
  
| Category         | Tools/Tech                                |
|------------------|--------------------------------------------|
| Auth             | bcrypt,         JWT            |
| Backend          | Flask, RESTful API, validation, file I/O          |
| Frontend         | React, AG Grid, Chart.js        |
| Storage          | SQLite (DB), Filesystem (resumes)          |
| Deployment       | Docker, Docker Compose           |
| PDF Generation   | PDFKit                         |
| Email            | SMTP (SendGrid)                            |
| Security         | RBAC, audit logs, secure endpoints         |

**Auth (bcrypt, JWT):**

bcrypt secures user passwords through strong hashing, while JWT enables stateless, scalable session management with embedded user roles for easy access control.


**Backend (Flask, RESTful API, validation, file I/O):**

 Flask provides a lightweight and flexible framework to build RESTful APIs. Validation ensures data integrity and security, while file I/O handles resume uploads efficiently.


**Frontend (React, AG Grid, Chart.js):**

 React allows building dynamic, responsive UIs; AG Grid provides powerful data grid features for allocation management; Chart.js supports clear data visualization in dashboards.


**Storage (SQLite, Filesystem):**

 SQLite offers a simple, serverless relational database for storing structured data, while the filesystem efficiently manages resume files by storing them separately.

**Deployment (Docker, Docker Compose):**

In the CI pipeline, Docker containers run the backend and frontend services together to ensure builds and deployments are consistent, isolated, and reproducible. 


**PDF Generation (PDFKit):**
 
 PDFKit enables automated generation of professional PDF reports and feedback forms.


**Email (SMTP with SendGrid):**

 SMTP via SendGrid ensures reliable and scalable email delivery for notifications and communications.


**Security (RBAC, audit logs, secure endpoints):**

 Role-Based Access Control enforces permission management; audit logs provide accountability; secure endpoints protect sensitive data and operations.



## Tech Stack
Identify the “tech stack” you are using. This includes the technology the user is using to interact with your software (e.g., a web browser, an iPhone, any smartphone, etc.), the technology required to build the interface of your software, the technology required to handle the logic of your software (which may be part of the same framework as the technology for the interface), the technology required to handle any data storage, and the programming language(s) involved. You may also need to use an established API, in which case, say what that is. (Please don’t attempt to build your API in this course as you will need years of development experience to do it right.) You can explain your choices in a paragraph, in a list of bullet points, or a table. Just make sure you identify the full tech stack.
For each choice you make, provide a short justification based on the current trends in the industry. For example, don’t choose an outdated technology because you learned it in a course. Also, don’t choose a technology because one of the team members knows it well. You need to make choices that are good for the project and that meet the client’s needs, otherwise, you will be asked to change those choices.  Consider risk analysis. - Scott

## High-level risks
Describe and analyze any risks identified or associated with the project. 

## Assumptions and constraints
What assumptions is the project team making and what are the constraints for the project?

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

|  Category  | Aaditya | Gabriel | Jessica | Joshua | Joy MH |Joy U | Sammie | 
| ------------- | ------------- | ------------- | ------------- | ------------- | ------------- | ------------- | ------------- |
|  **Experience**  |  |  |  |  |  | I have experience developing web applications through academic and personal projects, using tools like Python, Java, REST APIs, and a bit of JavaScript and React. |I have some experience with website development from 310 and 360. In my 310 I used a framework and with 360 we did not. This, along with other projects, gave me experience with html, css, a small amount of js, python, SQL and java. |
|  **Good At**  |  |  |  |  |  | I'm good at developing practical software solutions, especially on the backend, quickly learning new technologies, and communicating effectively with team members. | My experience/understanding from those courses is frontend and database integration. I also enjoy/am good at planning aspects of projects and organization. |
|  **Expect to learn**  | Don’t ever leave this blank! We are all learning.  | Understanding your limits is important. Where do you expect you will need help? | It may not be technical skills. You may be a good coder but never worked with people in a team. Maybe you built a web- site but not used a framework. | It may also be a theoretical concept you already learned but never applied in practice. | Think about different project aspects: design, data security, web security, IDE tools, inte- gration testing, CICD, etc. There will be something. | I expect to continue leveling up my backend skills and learn more about frontend development, especially creating responsive and user-friendly interfaces. | I mostly want to work on fine tuning the skills that I enjoy but am open to learning more about back-end and security. |

Use this opportunity to discuss with your team who **may** do what in the project. Make use of everyone’s skill set and discuss each person’s role and responsibilities by considering how everyone will contribute.  Remember to identify project work (some examples are listed below at the top of the table) and course deliverables (the bottom half of the table). You might want to change the rows depending on what suits your project and team.  Understand that no one person will own a single task.  Recall that this is just an incomplete example.  Please explain how things are assigned in the caption below the table, or put the explanation into a separate paragraph so the reader understands why things are done this way and how to interpret your table.   Please note that this is just an example table and that you will need to complete this in more detail. - Scott

|  Category of Work/Features  | Aaditya | Gabriel | Jessica | Joshua | Joy MH |Joy U | Sammie | 
| ------------- | :-------------: | :-------------: | :-------------: | :-------------: | :-------------: | :-------------: | :-------------: |
|  **Project Management: Kanban Board Maintenance**  |   |  |   |  |  |  | :heavy_check_mark: |
|  **System Architecture Design**  |  |  |  |   |  | :heavy_check_mark: | | 
|  **User Interface Design**  |   |  |  |  |  | :heavy_check_mark: | :heavy_check_mark: |
|  **CSS Development**  |  |  |  |  |  |   | :heavy_check_mark:|
|  **Feature 1**  |   |  |  |  |  |  |  |
|  **Feature 2**  |   |  |  |  |  |  |  |
|  **...**  |  |  |  |  |  |  |  |
|  **...**  |  |  |  |  |  |  |  |
|  **...**  |  |  |  |  |  |  |  |
|  **Integration**  |  |  |  |  |  |  |  |
|  **Testing**  |  |  |  |  |  | :heavy_check_mark: |  |
|  **Database setup**  |  |  |   |   |  | :heavy_check_mark: | :heavy_check_mark: |
|  **Presentation Preparation**  |   |  |  |   |  | :heavy_check_mark: | :heavy_check_mark: |
|  **Design Video Creation**  |  |   |  |  |  |  | :heavy_check_mark: |
|  **Design Video Editing**  |   |   |  |  |  |  | :heavy_check_mark: |
|  **Design Report**  |   |  |  |  |  | :heavy_check_mark: | :heavy_check_mark: |
  **Final Team Report**  |  :heavy_check_mark: |  :heavy_check_mark: |  :heavy_check_mark: |  :heavy_check_mark: |  :heavy_check_mark: |  :heavy_check_mark: |  |
