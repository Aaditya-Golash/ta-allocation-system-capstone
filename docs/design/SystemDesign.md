# System Design

## Introduction

We are building a TA Allocation and Management System to streamline the process of assigning Teaching Assistants (TAs) to courses within the Department of Computer Science, Mathematics, Physics and Statistics. This system is designed to address the administrative overhead, communication gaps, and lack of transparency currently faced by students, instructors, TA coordinators, and departmental administrators.

At a high level, the system enables:

- Students to apply for positions, track their application status, and view performance feedback.

- Instructors to request TA support, review assigned TAs, and provide feedback.

- TA Coordinators to oversee the entire allocation process which is to review applications, match students to courses based on preferences and qualifications, and monitor assignment coverage.

- Admins to configure system settings, manage users and ensure compliance with institutional policies.

By supporting clear and well-defined workflows for each user group, the system improves operational efficiency, reduces manual errors, and ensures fair and consistent TA placements across academic terms.

## System Architecture Design

Recall the system architecture slides and tell us which architecture pattern you are using and why (it may also be something not in the slides or be a combination). Provide more details about the components you have written, and where these components fit in the overall architecture so we can visualize how you have decomposed your system. Basically, this should all be captured in ONE diagram with the components on them and a few sentences explaining (i) why you chose this architecture and (ii) why the components are where you put them. If you want to just focus on a certain aspect of your system and not show the entire architecture for your system in the diagram, that should be fine as well.

## Use Case Models

The use case model for our system outlines the key interactions between four primary user roles, which are Students (TAs), Instructors, TA Coordinators, and Admins. Each actor has a specific set of tasks that reflect their real-world responsibilities in the TA allocation process.

This model helps ensure the system supports all critical workflows, from application and assignment to feedback and reporting, aligning with the goal of streamlining TA allocation and improving transparency across the department.


![Image](https://github.com/user-attachments/assets/4bf82618-f4bd-448c-8457-008999f49cda)
---
### Student
---
### Use Case 15. View Submitted Application

- **Primary Actor**: Student  
- **Description**: Describes the process by which a student views the status and details of their previously submitted TA applications from their dashboard.
- **Preconditions**: Student is logged into the system and has submitted at least one TA application
- **Postconditions**: Application status and details are displayed to the student.  

#### Main Scenario
1. Student logs into the system  
2. System loads the student dashboard
3. Navigates to “My Applications” section  
4. System retrieves a list of submitted applications  
5. Student selects an application to view  
6. System displays application details and current status (e.g. Pending, Accepted, Rejected)  

#### Extensions
- **4a. Student hasn’t submitted any application**  
  - 4a1. System displays a message: **“No applications found”**

---

### Instructor
---
### Use Case 16. View Assignments

- **Primary Actor**: Instructor  
- **Description**: Describes how an instructor views the TAs assigned to their courses directly from their dashboard after logging in.
- **Preconditions**: Instructor is logged into the system.
- **Postconditions**: Instructor sees a summary of assigned TAs per course on their dashboard.
  

#### Main Scenario
1. Instructor logs into the system  
2. System loads the instructor dashboard
3. System displays a list of courses the instructor is teaching
4. For each course, the system shows the names
5. When pressed a TA's name, the system shows the TA's contact info, and assigned hours of the TAs

#### Extensions
- **3a. No TAs are assigned**  
  - 3a1. System shows: **“No TA assigned to this course”**

---

### TA Coordinator
---
### Use Case 23. Notify Applicants of Results

- **Primary Actor**: TA coordinator  
- **Description**: Describes the process in which the TA coordinator notifies all student applicants of the results of their TA applications.  
- **Preconditions**: TA allocations have been finalized and application statuses are recorded in the system.  
- **Postconditions**: All applicants receive notifications and can view their results in the system.  

#### Main Scenario
1. TA coordinator logs into the system  
2. Navigates to the “Allocated TA” section  
3. Reviews allocation and confirms final list  
4. Selects the option to notify all applicants  
5. System sends notifications to students (via email)  
6. System updates each student's application status  

#### Extensions
- **4a. Allocations are not finalized**  
  - 4a1. System shows error message: **“Cannot notify applicants before finalizing results”**  
- **4b. TA coordinator wants to notify applicants individually instead of in bulk**  
  - 4b1. System provides option to select individual applicants
  - 4b2. TA coordinator selects applicants and sends notifications one-by-one
  - 4b3. System updates the status for only those notified applicants

---

### Admin
---

### Use Case: Admin Deletes a User Account

**Actor:** Admin (System Administrator)  
**Description:**  
The Admin deletes a user account to remove the user’s access and data from the system, typically for security, privacy, or administrative reasons.

#### Main Scenario
1. Admin logs into the system with appropriate credentials.  
2. Navigates to the “User Management” or “Accounts” section.  
3. Searches for the user account to be deleted.  
4. Selects the user account from the list.  
5. Chooses the “Delete Account” option.  
6. System asks for confirmation to delete the account.  
7. Admin confirms the deletion.  
8. System deletes the user account and all associated data according to retention policies.  
9. System displays a success message confirming the deletion.

#### Extensions
- **6a. Admin cancels the deletion**  
  - 6a1. System aborts the deletion process and returns to the user account details page without changes.  

---

## Database Design 

The following section outlines the updated **Entity-Relationship (ER) diagram** and corresponding data model for the TA Allocation and Management System. This structure uses a unified users table, supports flexible role-based access, clearly links TAs to courses, allows dynamic application questions, and enables robust review and assignment workflows.

![ER Diagram](docs\design\images\databasedesignER_v3.png)

---

### Entity Descriptions and Relationships

---

#### **users**
- `user_id`: Primary Key  
- `cwl`, `email`, `name`, `profile_picture_url`  
Represents all system users (students, instructors, schedulers, admins). Each user is assigned one or more roles.

---

#### **roles**
- `role_id`: Primary Key  
- `role_name`: Role identifier (e.g., `Student`, `Instructor`, `Scheduler`, `Admin`)  
Defines the types of access and responsibilities users may have.

---

#### **user_roles**
- Composite PK: (`user_id`, `role_id`)  
Maps users to their roles. Users may have multiple roles. Prevents duplicate user records across role-specific tables.

---

#### **courses**
- `course_id`: Primary Key  
- `course_code`, `title`, `term`, `instructor_id`, `category`  
Each course is owned by an instructor and optionally assigned a type (e.g., “Lab-heavy”, “Marking-only”).

---

#### **ta_applications**
- `application_id`: Primary Key  
- `student_id`, `course_id`, `application_date`, `status`  
Tracks applications from students to TA roles in specific courses. Status can include: `Pending`, `Reviewed`, `Rejected`, or `Hired`.

---

#### **application_questions**
- `question_id`: Primary Key  
- `course_id`: Optional foreign key for course-specific questions  
- `question_text`, `question_type`, `is_required`, `order_index`  
Stores dynamic questions for the TA application form. Supports text, checkbox, radio, etc.

---

#### **application_responses**
- `response_id`: Primary Key  
- `application_id`, `question_id`, `response_text`  
Stores each applicant’s answers to the dynamic application questions.

---

#### **ta_reviews**
- `review_id`: Primary Key  
- `student_id`, `course_id`, `reviewer_id`, `action`, `content`, `review_date`  
Instructor reviews of student applicants for a course. `action` may be `Preferred`, `Denied`, or `Hired`. `content` holds qualitative feedback.

---

#### **ta_assignments**
- `assignment_id`: Primary Key  
- `student_id`, `course_id`, `scheduler_id`, `admin_id`, `staff_email`, `assignment_start`, `assignment_end`, `is_active`, `auto_expire`, `expired_by_admin`, `assigned_date`  
Represents final assignment of a TA to a course. Created by a TA Scheduler and approved by an Admin.

---

### Cardinality Summary

| Relationship                          | Type           |
|--------------------------------------|----------------|
| User → User Roles                    | 1 : 0..*       |
| Role → User Roles                    | 1 : 0..*       |
| Instructor → Courses                 | 1 : 0..*       |
| Student → TA Applications            | 1 : 0..*       |
| Course → TA Applications             | 1 : 0..*       |
| Application → Application Responses  | 1 : 0..*       |
| Question → Application Responses     | 1 : 0..*       |
| Instructor → TA Reviews              | 1 : 0..*       |
| (Student, Course) → TA Reviews       | 1 : 0..*       |
| TA Application → TA Assignment       | 1 : 0..1       |
| Scheduler → TA Assignments           | 1 : 0..*       |
| Admin → TA Assignments               | 1 : 0..*       |

---

### Why This Model?

This model better reflects UBC’s real-world allocation structure, based on clarifications from Dr. Scott Fazackerley and peer feedback:
- Unified user table simplifies account management and prevents identity conflicts across roles
- Role assignments via a separate table allow users to hold multiple roles (e.g., Instructor + Admin)
- TA-to-course assignments are explicitly defined, supporting auditability and reporting
- Decoupled reviews make it easier to collect feedback per course and applicant
- Course categories help distinguish between different TA responsibilities
- Dynamic application questions and responses allow the intake form to be edited without code changes
- Expandable design allows future integration with dashboards, microservices, notifications, or advanced reporting

---

Note: “TA Coordinator” was renamed to **TA Scheduler** to avoid confusion with the informal “TA captain” designation, which refers to a senior TA and not a separate system role.




## Data Flow Diagrams
In the below section is an overview of the data flow design for the TA Allocation & Management System. We begin with a high‐level diagram (Level 0) to show how the system interacts with external entities, then examine a more detailed Level 1 Data Flow Diagram that focuses on the systems core processes and data stores.

## Data Flow Diagram Level 0

![level0dfdfinalfinal](https://github.com/user-attachments/assets/927823cc-a1e8-4622-a6db-999a2cd7dc06)

Entities/Key Data Flows:
- TAs (Students) submit their applications, accept or decline offers, and receive feedback.
- Instructors send TA requests and receive notifications when TAs are assigned.
- TA Coordinators assign or override TA assignments and get status updates and statistics.
- Admins view TA assignments and create instructor accounts.

## Data Flow Diagram Level 1

![Level1final](https://github.com/user-attachments/assets/0ada2a61-ea40-44c3-a48c-a6baa8acff69)

Key Processes/Dataflows:

Process 1: Application Management
- Receives new TA applications from students and updates application status.
- Reads from and writes to Applications.
- Sends status updates back to TAs.

Process 2: Request Management
- Collects TA request forms from instructors, specifying qualifications and course details.
- Reads from and writes to Requests.

Process 3: User Management
- Handles all account-related tasks (registration, login, profile updates) for TAs, instructors, and admins.
- Reads from and writes to User Accounts.
- Ensures role-based access so only authorized users can perform certain actions.

Process 4: Assignment Management
- Merges application data and request data, allowing TA Coordinators to assign or override assignments.
- Writes final assignment records into Assignments.

Process 5: Notification Management
- Sends email/system notifications when assignments change.
- Sends notifications to TAs, instructors, and TA Coordinators.

Process 6: Feedback Management
- Takes instructor provided feedback on TA assignments and stores it in Feedback.
- Allows TAs to retrieve their feedback.

Process 7: Reporting and Analytics
- Generates summary reports.
- Returns reports/statistics to TA Coordinators and admins.

Data Stores:
-	User Accounts: All user profiles, credentials, and roles.
-	Applications: All TA application records.
-	Requests: Instructor-submitted TA request forms.
-	Assignments: Final TA course assignments and status.
- System Logs: Statistics and generated reports.
- Feedback: All TA feedback records.

## User Interface (UI) Design

The team is required to put forward a series of UI mock-ups that will be used as starting points for the design of the system   They can be minimal but the team will need to  have at least made some choices about the interaction flow of the application.  You should consider the different major aspects of user interactions and develop UI mockups for those (think about the different features/use cases and what pages are needed; you will have a number most likely).  Additionally, create a diagram to explain the navigation flow for the MVP  prototype (and any alternate flows).  When considering your UI, think about usability, accessibility, desktop and mobile uses.  As a team, you will need to discuss design choices for the system.



### Student Portal 
The student portal would consist of a Dashboard, candidate home, timetable (a goal for us currently), and a settings page.

The dashboard would show available TA positions being offered. Each one would include the course being offered and a brief description of the responsabilities. Students would be able to hit apply directly from the dashboard or get more info by clicking on the listing. If a student does not meet the requirements set by the instructor the listing will not be avialable for them to apply to.

![alt text](image-7.png)

Clicking on the listing would open up a more detailed view of the position. The position page would include the professor, responsabilities, and the required courses needed to be a TA for this class. It would also include a button to apply with.

![alt text](image-8.png)

The candidate home page would show a student the positions they submitted for, including the course name, instructor, when they submitted and where their application is in the submission progress. The home page would also show them tasks such as if they have been assigned a position or a proctar assignment for grad students. There will also be a suggested positions section where positions a student has not applied for but are in the same faculty as other positions they have applied for.

![alt text](image-14.png)

A student will be able to click into their assigned positions and either accept or decline the position. For an exam the TA will be able to see the information about when and where the exam is located.

![alt text](image-11.png)
![alt text](image-13.png)

The settings page will allow a student to:
- change their information such as email, photo, or password
- Adjust email preferences
- Upload their schedule
- Upload their resume

![alt text](image-9.png)
![alt text](image-10.png)

If we have the resources to implement the timetable functions a student will be able to see their school schedule and also their TA-associated time blocks such as lab instruction time.

![alt text](image-12.png)

### Instrcutor Portal
The instructor page will be made up of an instructor dashboard, request form and a settings page.

The instructor dashboard shows 2 pieces of information. The status of their TA request for each course they have and what students have been assigned to each class.

![alt text](image-2.png)

The course display shows which courses they are teahcing, the number of labs, the status of their request for TAs, and the current number of TA's they have been assigned. There is also a request button which directs to the request form.

The other piece of show information if who has been assigned to their courses. Each students name is clickable whic links to that students review page.

The request form allows the instructor to set requirements for their TA's if they so choose. The form consists of choosing what course the instructor is requesting for, the number of TA's required, a minimum GPA of the requested TA's, if the student has to have taken the course before, a specified grade in the course they're applying to, how recently the TA took the course, if there is a required academic level, if the student has TA'd before, a minimum rating if the student has TA'd in the past and preffered roles for the students.

![alt text](image-3.png)

The review page will bring up a specific student's information showing their previous reviews if they have TA'd before including a rating, their year, their program and comments. There will also be a button for the instructor to leave a review of the student. Clicking that links to the review form where the instructor is able to fill out a likert scale questionnaire based on their experience of working with the TA as well as leaving comments.

![alt text](image-5.png)
![alt text](image-6.png)

The instructor will also have a settings page similar to the students setting page but it will the ability to set default requirements for TA requests.

![alt text](image-4.png)

### General Pages
We will include an about page where we explain the purpose and general use of our system. This will also include access to view the code we used, the developers personal github pages, and any attributions included in the program. 

![alt text](image.png)

We will also include a help page to help users using the system for the first time, a FAQ section, and a contact option.

![alt text](image-1.png)