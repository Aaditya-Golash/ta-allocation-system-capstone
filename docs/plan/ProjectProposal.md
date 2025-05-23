# Project Proposal for \<project number\>

**Team Number:** \<team number\>

**Team Members:** \<List your team members\>

## Overview:

### Project purpose or justification (UVP)

What is the purpose of this software? What problem does it solve? What is the unique value proposition? Why is your solution better than others?

We are creating a web application to help the Computer Science department manage how TAs (teaching assistants) get assigned to courses. The current system is not the most efficient as students have to reapply every year even if they’ve TA’d before. Students also do no have access to the process of the application process. This leaves their being notified of being assigned to a course quite close to the semester. For students who rely on the income of this part-time work, having to wait can be stressful if they ultimately need to find part-time work elsewhere.

The system is inefficient and lacks transparency as students don't know what's going on with their applications.

#### The system will act as 
- an application portal for students 
- an assignment viewing platform for TA's
- a matching notification system for both TA's and instructors
- a communication platform between instructors and their TA's
- a requirements gathering platform for instructors to detail what they need of a potential TA

#### What Makes Our App Different (and Better)?
The main improvement of our application is that everything will be in one spot. From the application process, to being assigned to a course, the assignments a TA recieves in that course, communication and notifications from instructors will all be in one location. Once the course ends TA's are still saved in the system and need not fully re-apply in future semesters. 

This also means the TA's can track their applications and help them plan for their semesters working needs. 

The application will also assist in calrifying what instructors need from their TA's, making the assignment of TA's to courses clearer for the administrators of the system. This helps everyone stay on the same page in terms of instructors needs and their TA's capabilities. 

The system would help instructors more easily communicate their needs and possibly request TA's they've had previously if they knew that TA worked for them before. Or if there was a TA they were dissatisfied with the system will allow the instructor to ensure they end up with a different TA.

Overall this system will be more efficient and more transparent. This will allow to ensure that no one is left behind or misinformed. Instead of chasing emails and re-applying every year the application will keep everything all in one place. Students, instructors and admins will all benefit from a smoother and more organized system. 


### High-level project description and boundaries

Describe your MVP in a few statements and identify the boundaries of the system. 

The MVP (Minimal Viable Product) is a system to manage TA applications and assignments more efficiently.

TAs can create an account, apply to courses, track their application status, and accept or decline offers.

Instructors can submit TA requests for their courses and approve or decline assigned TAs.

Admins can manage user accounts and assign TAs to courses.

### Included Capabilities
#### TA's
TA's will be able to
- Create, login and logout of their account
- Apply to a TA position
- accept or decline their assigned course
- view the other TA's of the course
- modify or delete their application
- recieve emails when assigned new tasks


#### Instructors
Instructors will
- have their accounts created for them by admin team
- be able to login and logout of their account
- fill out TA request forms for each class that will explain what they are looking for in a TA such as:
   - year standing
   - GPA
   - if they have worked as a TA before
   - certain classes the TA should have taken
   - the number of TA's they require
- approve or decline a TA assigned to them
- assign, modify and delete tasks for their TA's


#### Admins
Admins will be able to
- create, modify and remove accounts both for TA's and instructors
- Assign or remove TA's to a course

#### Boundaries 
The system will be a communication and application platform. The application will not
- Auto assign TA's to courses
- Check time conflicts of schedules
- No internal messaging system
- No system for tracking assignments
- No analytics for admins


### Measurable project objectives and related success criteria (scope of project)

Make sure to use simple but precise statement of goals for the project that will be included when it the project is completed.  Rememeber that goals must be clear and measurable and **SMART**.  It should be clearly understood what success means to the project and how the success will be measured (as a high level, what is success?). 

Lorem ipsum dolor sit amet, consectetuer adipiscing elit. Ut purus elit, vestibulum ut, placerat ac, adipiscing vitae, felis. Curabitur dictum gravida mauris. Nam arcu libero, nonummy eget, consectetuer id, vulputate a, magna. Donec vehicula augue eu neque. Pellentesque habitant morbi tristique senectus et netus et malesuada fames ac turpis egestas. Mauris ut leo. Cras viverra metus rhoncus sem. Nulla et lectus vestibulum urna fringilla ultrices. Phasellus eu tellus sit amet tortor gravida placerat. Integer sapien est, iaculis in, pretium quis, viverra ac, nunc. Praesent eget sem vel leo ultrices bibendum. Aenean faucibus. Morbi dolor nulla, malesuada eu, pulvinar at, mollis ac, nulla. Curabitur auctor semper nulla. Donec varius orci eget risus. Duis nibh mi, congue eu, accumsan eleifend, sagittis quis, diam. Duis eget orci sit amet orci dignissim rutrum.

Lorem ipsum dolor sit amet, consectetuer adipiscing elit. Ut purus elit, vestibulum ut, placerat ac, adipiscing vitae, felis. Curabitur dictum gravida mauris. Nam arcu libero, nonummy eget, consectetuer id, vulputate a, magna. Donec vehicula augue eu neque. Pellentesque habitant morbi tristique senectus et netus et malesuada fames ac turpis egestas. Mauris ut leo. Cras viverra metus rhoncus sem. Nulla et lectus vestibulum urna fringilla ultrices. Phasellus eu tellus sit amet tortor gravida placerat. Integer sapien est, iaculis in, pretium quis, viverra ac, nunc. Praesent eget sem vel leo ultrices bibendum. Aenean faucibus. Morbi dolor nulla, malesuada eu, pulvinar at, mollis ac, nulla. Curabitur auctor semper nulla. Donec varius orci eget risus. Duis nibh mi, congue eu, accumsan eleifend, sagittis quis, diam. Duis eget orci sit amet orci dignissim rutrum.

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
What can the user do with your software? If there are multiple user groups, explain it from each of their perspectives. These are what we called *user scenarios* back in COSC 341. Use subsections if needed to make things more clear. Make sure you tell a full story about how the user will use your software. An MVP is a minimal and viable, so don’t go overboard with making things fancy (to claim you’ll put in a ton of extra features and not deliver in the end), and don’t focus solely on one part of your software so that the main purpose isn’t achievable. Scope wisely.  Don't forget about journey lines to describe the user scenarios.  

Lorem ipsum dolor sit amet, consectetuer adipiscing elit. Ut purus elit, vestibulum ut, placerat ac, adipiscing vitae, felis. Curabitur dictum gravida mauris. Nam arcu libero, nonummy eget, consectetuer id, vulputate a, magna. Donec vehicula augue eu neque. Pellentesque habitant morbi tristique senectus et netus et malesuada fames ac turpis egestas. Mauris ut leo. Cras viverra metus rhoncus sem. Nulla et lectus vestibulum urna fringilla ultrices. Phasellus eu tellus sit amet tortor gravida placerat. Integer sapien est, iaculis in, pretium quis, viverra ac, nunc. Praesent eget sem vel leo ultrices bibendum. Aenean faucibus. Morbi dolor nulla, malesuada eu, pulvinar at, mollis ac, nulla. Curabitur auctor semper nulla. Donec varius orci eget risus. Duis nibh mi, congue eu, accumsan eleifend, sagittis quis, diam. Duis eget orci sit amet orci dignissim rutrum.

### Requirements:
In the requirements section, make sure to clearly define/describe the **functional** requirements (what the system will do), **non-functional** requirements (performane/development), **user requirements (what the users will be able to do with the system and **technical** requirements.  These requirements will be used to develop the detailed uses in the design and form your feature list.
#### Functional Requirements:
- Describe the characteristics of the final deliverable in ordinary non-technical language
- Should be understandable to the customers
- Functional requirements are what you want the deliverable to do

#### Non-functional Requirements:
- Specify criteria that can be used to judge the final product or service that your project delivers
- List restrictions or constraints to be placed on the deliverable and how to build it; remember that this is intended to restrict the number of solutions that will meet a set of requirements.

#### User Requirements:
- Describes what the user needs to do with the system (links to FR)
- Focus is on the user experience with the system under all scenarios

#### Technical Requirements:
- These emerge from the functional requirements to answer the questions: 
-- How will the problem be solved this time and will it be solved technologically and/or procedurally? 
-- Specify how the system needs to be designed and implemented to provide required functionality and fulfill required operational characteristics.
  
## Tech Stack
Identify the “tech stack” you are using. This includes the technology the user is using to interact with your software (e.g., a web browser, an iPhone, any smartphone, etc.), the technology required to build the interface of your software, the technology required to handle the logic of your software (which may be part of the same framework as the technology for the interface), the technology required to handle any data storage, and the programming language(s) involved. You may also need to use an established API, in which case, say what that is. (Please don’t attempt to build your API in this course as you will need years of development experience to do it right.) You can explain your choices in a paragraph, in a list of bullet points, or a table. Just make sure you identify the full tech stack.
For each choice you make, provide a short justification based on the current trends in the industry. For example, don’t choose an outdated technology because you learned it in a course. Also, don’t choose a technology because one of the team members knows it well. You need to make choices that are good for the project and that meet the client’s needs, otherwise, you will be asked to change those choices.  Consider risk analysis. 

## High-level risks
Describe and analyze any risks identified or associated with the project. 

## Assumptions and constraints
What assumptions is the project team making and what are the constraints for the project?

## Summary milestone schedule

Identify the major milestones in your solution and align them to the course timeline. In particular, what will you have ready to present and/or submit for the following deadlines? List the anticipated features you will have for each milestone, and we will help you scope things out in advance and along the way. Use the table below and just fill in the appropriate text to describe what you expect to submit for each deliverable. Use the placeholder text in there to guide you on the expected length of the deliverable descriptions. You may also use bullet points to clearly identify the features associated with each milestone (which means your table will be lengthier, but that’s okay).  The dates are correct for the milestones.  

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
Use the table below to help line up everyone’s strengths and areas of improvement together. The table should give the reader some context and explanation about the values in your table.

For **experience** provide a description of a previous project that would be similar to the technical difficulty of this project’s proposal.  None, if nothing
For **good At**, list of skills relevant to the project that you think you are good at and can contribute to the project.  These could be soft skills, such as communication, planning, project management, and presentation.  Consider different aspects: design, coding, testing, and documentation. It is not just about the code.  You can be good at multiple things. List them all! It doesn’t mean you have to do it all.  Don’t ever leave this blank! Everyone is good at something!

|  Category  | Team Member 1 | Team Member 2 | Team Member 3 | Team Member 4 | Team Member 5 | Team Member 6 | 
| ------------- | ------------- | ------------- | ------------- | ------------- | ------------- | ------------- |
|  **Experience**  |  |  |  |  |  |  | 
|  **Good At**  |  |  |  |  |  |  | 
|  **Expect to learn**  | Don’t ever leave this blank! We are all learning.  | Understanding your limits is important. Where do you expect you will need help? | It may not be technical skills. You may be a good coder but never worked with people in a team. Maybe you built a web- site but not used a framework. | It may also be a theoretical concept you already learned but never applied in practice. | Think about different project aspects: design, data security, web security, IDE tools, inte- gration testing, CICD, etc. There will be something. | Don’t ever leave this blank! We are all learning. | 

Use this opportunity to discuss with your team who **may** do what in the project. Make use of everyone’s skill set and discuss each person’s role and responsibilities by considering how everyone will contribute.  Remember to identify project work (some examples are listed below at the top of the table) and course deliverables (the bottom half of the table). You might want to change the rows depending on what suits your project and team.  Understand that no one person will own a single task.  Recall that this is just an incomplete example.  Please explain how things are assigned in the caption below the table, or put the explanation into a separate paragraph so the reader understands why things are done this way and how to interpret your table.   Please note that this is just an example table and that you will need to complete this in more detail.

|  Category of Work/Features  | Team Member 1 | Team Member 2 | Team Member 3 | Team Member 4 | Team Member 5 | Team Member 6 | 
| ------------- | :-------------: | :-------------: | :-------------: | :-------------: | :-------------: | :-------------: |
|  **Project Management: Kanban Board Maintenance**  | :heavy_check_mark:  |  | :heavy_check_mark:  |  |  |  | 
|  **System Architecture Designt**  |  | :heavy_check_mark:  | :heavy_check_mark:  | :heavy_check_mark:  |  |  | 
|  **User Interface Design**  | :heavy_check_mark:  | :heavy_check_mark: |  |  |  |  | 
|  **CSS Development**  | :heavy_check_mark:  |  |  |  |  | :heavy_check_mark:  | 
|  **Feature 1**  | :heavy_check_mark:  |  |  |  |  |  | 
|  **Feature 2**  | :heavy_check_mark:  |  |  |  |  |  | 
|  **...**  |  |  |  |  |  |  | 
|  **Database setup**  |  |  | :heavy_check_mark:  | :heavy_check_mark:  |  |  | 
|  **Presentation Preparation**  | :heavy_check_mark:  |  |  | :heavy_check_mark:  |  |  | 
|  **Design Video Creation**  |  | :heavy_check_mark:  | :heavy_check_mark:  |  |  |  | 
|  **Design Video Editing**  | :heavy_check_mark:  | :heavy_check_mark:  |  |  |  |  | 
|  **Design Report**  | :heavy_check_mark:  |  |  |  |  |  | 
  **Final Team Report**  |  :heavy_check_mark: |  :heavy_check_mark: |  :heavy_check_mark: |  :heavy_check_mark: |  :heavy_check_mark: |  :heavy_check_mark: | 
