## Friday (13/6)

### Timesheet

![image](https://github.com/user-attachments/assets/95fcfc6a-b001-432c-af91-7d8738a29223)


### Current Tasks (Provide sufficient detail)
  * Created PR [#154](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/154)
  * Team Meeting
  * Meeting with Scott to discuss team dynamics, how to move forward, and our tech stack
  * catching up on logs
  * Reviewing PRs
    * [#144](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/144), [#145](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/145), [#146](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/146). [#148](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/148). [#153](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/153), [#156](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/156)

---

## Saturday (14/6)

### Timesheet

![image](https://github.com/user-attachments/assets/d84f73a2-bf40-4d80-b742-d44c1f1bc58a)


### Current Tasks (Provide sufficient detail)
  * Reviewed [#157](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/157)
    * Helped refine this PR and set up the environment with the author
    * This required lots of bug fixing and issue solving, as there were a lot of issues with setting up the environment across the teams machines
  * Created [#158](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/158)

---

## Sunday (15/6)

### Timesheet

![image](https://github.com/user-attachments/assets/9f280d7f-7320-434a-89cc-102f83660352)


### Current Tasks (Provide sufficient detail)
  * Reviewed [#162](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/162)
  * Tracking down new issues and installation problems and fixing them
  * reviewing code base and refining structure/strategies with the team

---

## Monday (16/6)

### Timesheet

![image](https://github.com/user-attachments/assets/153743e3-af79-43a9-b50a-d931cf60b16d)

*<sub>\*Note: this includes some of Tuesday time due to working past midnight into the next day</sub>*

### Current Tasks (Provide sufficient detail)
  * Reviewed PRs
    * [#162](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/162), [#163](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/163), [#164](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/164), [#167](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/167), [#170](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/170), [#172](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/172)
  * Bug fixing
  * Creating Features:
    * Admin page lists users [#166](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/166)
    * Admin can delete users [#168](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/168)
    * Admin can create users [#171](https://github.com/UBCO-COSC499-S2025/ta-allocation-system-capstone-team-7/pull/171)
---

### Misc. Tasks from the cycle (12/6-15/6)
  * #1: 
  * #2: 
  * #3: 

---

### Progress Update (since 12/6/2024) 
<table>
    <tr>
        <td><strong> TASK/ISSUE # </strong></td>
        <td><strong> STATUS </strong></td>
    </tr>
    <tr>
        <!-- Task/Issue # -->
        <td> Admin Delete Users #168 </td>
        <!-- Status -->
        <td> Complete </td>
    </tr>
    <tr>
        <!-- Task/Issue # -->
        <td> Admin Create Users #171 </td>
        <!-- Status -->
        <td> Complete </td>
    </tr>
    <tr>
        <!-- Task/Issue # -->
        <td> Reverse Proxy setup </td>
        <!-- Status -->
        <td> In Progress </td>
    </tr>
</table>

### Cycle Goal Review (Reflection: what went well, what was done, what didn't; Retrospective: how is the process going and why?)
This cycle was very rough. We completely overhauled our system and had to start fresh, but also needed to have something presentable for Tuesday. The re-made project was up in development before I had a chance to sit down and get the new architecture planned, so we did not dockerize our project. The combination of the short timeline, no Docker, and everyone working on all parts of the system meant that integration was a nightmare. We frequently ran into problems with getting a consistent dev environment across our devices, and this lead to a lot of dev downtime. We also did not have a plan for clear backend vs frontend logic, so a lot of work was dependent on other peoples' work, which led to further down time. There has been a push for better documentation of our project while we are in development, and I think it is something that the entire team needs to get behind and in the practice of. Many of the PRs we had outlined instructions on how to use things and how to set up the environment, but I think that this is something that needs to be in its own README or guide on our codebase and not just in a PR on GitHub.

### Next Cycle Goals (What are you going to accomplish during the next cycle)
  * setup the nginx reverse proxy
  * dockerize our project to avoid further headaches with dev environments
  * get proper documentation and commenting on our codebase
  * get automated testing up and running
  * move forward with a "test first" mindset; defining the tests first and then the code
