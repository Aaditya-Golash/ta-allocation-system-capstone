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

The following section outlines the updated **Entity-Relationship (ER) diagram** and corresponding data model for the TA Allocation and Management System. This structure separates users (students, instructors, admins, and TA Schedulers), preserves data integrity, and supports workflows around TA applications, reviews, and assignments.

![ER Diagram](docs/design/images/db_design_updated.png)

### Entity Descriptions and Relationships

---

#### **students**
- `student_id`: Primary Key  
- `cwl`, `email`, `program`, `year`  
Represents students eligible to apply for TA positions. One student may apply for many courses.

---

#### **tas**
- `student_id`: PK & FK to `students`  
- `staff_email`, `last_active_date`  
Students who are selected and active as TAs. One-to-one relationship with a student.

---

#### **instructors**
- `instructor_id`: PK  
- `cwl`, `email`, `department`  
Instructors can review TA applications and submit TA requests. One-to-many with courses and reviews.

---

#### **ta_schedulers**
- `scheduler_id`: PK  
- `cwl`, `email`, `name`  
TA Schedulers are designated system users who manage allocation and scheduling of TAs to courses. They do not represent TAs themselves and are distinct from instructor or admin roles. This replaces the earlier "TA Coordinator" role name to avoid confusion with TA leadership positions.

---

#### **admins**
- `admin_id`: PK  
- `cwl`, `email`  
System administrators who oversee the platform and finalize TA assignments.

---

### **courses**
- `course_id`: PK  
- `title`, `term`, `instructor_id`  
Each course is linked to an instructor. A course can receive many TA applications.

---

#### **ta_applications**
- `application_id`: PK  
- `student_id`, `course_id`, `application_date`, `status`  
Represents a student’s application to become a TA for a specific course.

---

#### **ta_reviews**
- `review_id`: PK  
- `application_id`, `instructor_id`, `action`, `review_date`  
Instructor feedback on each TA application. These actions are advisory and do not finalize assignment.

---

#### **ta_assignments**
- `assignment_id`: PK  
- `application_id`, `scheduler_id` (assigned by TA Scheduler), `admin_id`, `staff_email`, `assignment_start`, `assignment_end`, `is_active`, `auto_expire`, `expired_by_admin`  
Final assignment of a student to a course as a TA. Proposed by the TA Scheduler and officially approved by an Admin.

---

### Cardinality Summary

| Relationship                        | Type           |
|------------------------------------|----------------|
| Student → TA                       | 1 : 0..1       |
| Student → TA Applications          | 1 : 0..*       |
| Instructor → Course                | 1 : 0..*       |
| Course → TA Applications           | 1 : 0..*       |
| Instructor → TA Reviews            | 1 : 0..*       |
| TA Application → TA Reviews        | 1 : 0..*       |
| TA Application → TA Assignment     | 1 : 0..1       |
| TA Scheduler → TA Assignment       | 1 : 0..*       |
| Admin → TA Assignment              | 1 : 0..*       |

---

### Why This Model?

This model better reflects UBC's real-world allocation structure, based on clarifications from Dr. Scott Fazackerley.  
- **TA Schedulers** handle the actual matching and scheduling of TAs to courses  
- **Admins** formally approve those assignments  
- **Instructors** provide input and preferences, but do not make final decisions  
- Distinguishing between a TA Scheduler (user role) and a TA captain (within-course TA leader) ensures clarity and minimizes confusion  
- This modular, normalized structure supports future microservice-oriented backend design, enabling separate services for auth, application management, scheduling, and notifications

---

Note: “TA Coordinator” was renamed to **TA Scheduler** to avoid confusion with the informal “TA captain” designation, which is simply a TA user with extra responsibilities—not a separate user role.


## Data Flow Diagram (Level 0/Level 1)

The team is required to create comprehensive Level 0 and Level 1 Data Flow Diagrams (DFDs) to visually represent the system’s data flow, including key processes, data stores, and data movements.  The deliverables will include a high-level context diagram, a detailed Level 1 DFD, and supporting documentation to facilitate the understanding of data movement within the system.   Remember that within a L1 DFD, the same general level of abstraction should apply to all processes (review 310 notes for guidance),

## User Interface (UI) Design

The team is required to put forward a series of UI mock-ups that will be used as starting points for the design of the system   They can be minimal but the team will need to  have at least made some choices about the interaction flow of the application.  You should consider the different major aspects of user interactions and develop UI mockups for those (think about the different features/use cases and what pages are needed; you will have a number most likely).  Additionally, create a diagram to explain the navigation flow for the MVP  prototype (and any alternate flows).  When considering your UI, think about usability, accessibility, desktop and mobile uses.  As a team, you will need to discuss design choices for the system.
