# System Design

## Introduction

Start with a brief introduction of **what** you are building, reminding the reader of the high-level usage scenarios (project purpose).   Complete each section with the required components.  Don't forget that you can include [images in your markdown](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#images).  

Start each section with a lead-in, detailing what it is.  Also, do not just have a collection of images.   Each diagram must be explained clearly. **Do not assume that the reader understands the intentions of your designs**.

## System Architecture Design

Recall the system architecture slides and tell us which architecture pattern you are using and why (it may also be something not in the slides or be a combination). Provide more details about the components you have written, and where these components fit in the overall architecture so we can visualize how you have decomposed your system. Basically, this should all be captured in ONE diagram with the components on them and a few sentences explaining (i) why you chose this architecture and (ii) why the components are where you put them. If you want to just focus on a certain aspect of your system and not show the entire architecture for your system in the diagram, that should be fine as well.

## Use Case Models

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

Provide an ER diagram of the entities and relationships you anticipate having in your system (this will most likely change, but you need a starting point).  In a few sentences, explain why the data is modelled this way and what is the purpose of each table/attribute.  For this part, you only need to have ONE diagram and an explanation.

## Database Design

The following section outlines the **Entity-Relationship (ER) diagram** and corresponding data model that supports the TA Allocation and Management System. This design is focused on separating roles (students, instructors, admins), ensuring data integrity, and enabling clear workflows around TA applications, reviews, and assignments. This is our **initial design** and may evolve as requirements become more refined.

![ER Diagram](docs/design/images/databasedesignER.png)

### Entity Descriptions and Relationships

---

### **students**
Represents UBC students who can apply to become TAs.

- `student_id`: Primary Key
- `cwl`: UBC login (unique)
- `email`: Student email (unique)
- `program`: Academic program (e.g., BSc CS)
- `year`: Academic year (e.g., 3)

Each student can apply to multiple courses and may eventually become a TA.

---

### **tas**
Represents students who have been selected as TAs.

- `student_id`: PK and FK from `students` (1-to-1 relationship)
- `staff_email`: UBC-issued staff email for TA access
- `last_active_date`: Timestamp of last active assignment

A student **may or may not** be a TA. Every TA is a student.

---

### **instructors**
Represents course instructors who post positions and review applications.

- `instructor_id`: Primary Key
- `cwl`: Unique login
- `email`: UBC instructor email
- `department`: Department they belong to

Each instructor can review multiple applications and teach many courses.

---

### **admins**
UBCO IT staff who approve and assign TAs.

- `admin_id`: Primary Key
- `cwl`: Admin CWL
- `email`: Admin staff email

Admins are the only users with authority to finalize TA assignments.

---

### **courses**
Courses for which instructors may request TA support.

- `course_id`: Primary Key
- `title`: Course title
- `term`: Academic term
- `instructor_id`: FK to `instructors`

An instructor can teach **0..*** courses.  
Each course can receive **0..*** TA applications.

---

### **ta_applications**
Applications submitted by students to become a TA for a course.

- `application_id`: Primary Key
- `student_id`: FK to `students`
- `course_id`: FK to `courses`
- `application_date`: Date of application
- `status`: Pending, Reviewed, Hired, Rejected, etc.

Each application belongs to **1 student** and **1 course**.  
Each student may submit **0..*** applications.

---

### **ta_reviews**
Instructor’s evaluation of a TA application.

- `review_id`: Primary Key
- `application_id`: FK to `ta_applications`
- `instructor_id`: FK to `instructors`
- `action`: Preferred / Denied / Hired
- `review_date`: Timestamp of review

Each application can have **0..*** reviews.  
Each instructor can make **0..*** reviews.

---

### **ta_assignments**
Final assignment of a student as a TA, made by an admin.

- `assignment_id`: Primary Key
- `application_id`: FK to `ta_applications`
- `admin_id`: FK to `admins`
- `staff_email`: Assigned UBC TA staff email
- `assignment_start`: Start date of the assignment
- `assignment_end`: End date of the assignment
- `is_active`: Whether the TA is currently active
- `auto_expire`: Whether the system will auto-deactivate the TA
- `expired_by_admin`: If manually expired early

Each admin may approve **0..*** assignments.  
Each application can have **0..1** final assignment.

---

### Cardinality Summary

| Relationship                       | Type           |
|-----------------------------------|----------------|
| Student → TA                      | 1 : 0..1       |
| Student → TA Applications         | 1 : 0..*       |
| Instructor → Course               | 1 : 0..*       |
| Course → TA Applications          | 1 : 0..*       |
| Instructor → TA Reviews           | 1 : 0..*       |
| TA Application → TA Reviews       | 1 : 0..*       |
| TA Application → TA Assignment    | 1 : 0..1       |
| Admin → TA Assignments            | 1 : 0..*       |

---

### Why This Model?

This structure models **real-world UBC workflows**:
- Students can apply to many courses
- Instructors only **review**, but cannot assign
- Admins finalize all decisions
- TAs are **temporarily elevated students**, tracked via `ta_assignments`
- TA lifecycle (start/end dates, auto-expiry, staff emails) is captured
- The design is fully normalized and extendable for future logs, feedback, or reporting.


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
