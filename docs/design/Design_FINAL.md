# System Design and Analysis Report

## 1. Overview


## 2. System Architecture

This section outlines the system architecture for UBC Assign, our web application that streamlines the applications, assignments, and allocation of teaching assistants for UBC Okanagan's CMPS department. Our system was designed with these principles in mind:

- **Simplicity**: This web application caters to a very specific user group and will not have many users. This app offers a simple, but effective, architecture that fulfills the needs of the user groups without complexities that are unnecessary for this app from a more involved architecture.
- **Performance**: A microservices architecture requires many back-and-forth calls over the network for full functionality. A monolithic architecture reduces these requests, making it much faster and more responsive, especially with poor network connections.

Due to these constraints, our system uses the **monolithic, three-tiered architecture** design. The three-tiered model separates our app into three discrete layers: the user-facing layer, the application logic, and the database. This pattern gives the team a clear separation between the three categories of the system, which allows for more rapid and focused development on each individual component.

The project has dockerized containers for the database, reverse proxy, and database. The reverse proxy container holds our Nginx reverse proxy - a server that lies in between the web and our services that handles external requests. The Flask container holds all of our services and code, and is the entirety of the "app" part of our website. The database container holds our static info, such as users and their information, courses, and the status of TA applications.

### Three-Tier Architecture

<img width="211" height="381" alt="ThreeTier drawio" src="https://github.com/user-attachments/assets/90437c96-660d-4196-83ed-d9f381c5a5f9"/>



<img width="642" height="322" alt="SysArch drawio" src="https://github.com/user-attachments/assets/c7c06582-6397-4509-92c1-6758d9e94002" />


### Technology Stack
| Category | Tech | Rationale |
| -------- | ---- | --------- |
| Backend | Flask | Flask is a widely used and widely documented backend tool with a wide array of libraries in its ecosystem that are powerful and easy to use. Our team is very familiar with Python, the language Flask is built on, and the framework itself, so this reduced learning curves and paved a less intensive path for achieving the end product |
| Database | MySQL | MySQL is a very widely used and tested database, and is known for stability, community support, and documentation, which makes this a reliable choice for our system |
| Containerization | Docker | Docker virtually eliminates dependency issues, enforcing consistency across all sorts of environments. This means that development is more focused on actual development as opposed to being mired with the classic "it works on my machine" issues. Docker also makes it trivial to move to production, as the containers are easily portable. |
| Reverse Proxy | Nginx | The reverse proxy acts as an additional layer of security, hiding the internal services. It can also act as a load balancer if the app is scaled up across multiple servers. Nginx is well-documented integrations with the rest of our tech stack, making it easy to implement and troubleshoot. |
| Frontend Templating | Jinja | Jinja presents a clean separation of application logic and the user-facing layer, which makes the code easier to read, maintain, and modify flexibly. Jinja also creates pages server-side, which means fast rendering for users without needing a separate frontend or any complex client-side management, meaning that it will remain fast and efficient on any device. Jinja also integrates seamlessly with Flask, allowing us to inject Python logic directly into pages for a powerful templating system |

## 3. System Features


## 4. Status of System Features


## 5. UX Analysis


## 6. PM activities and WBS/FBS


## 7. Lessons Learned and Reflections


### Aaditya

### Gabriel

### Jessica

### Joshua

### Joy

### Sammie


## 8. Installation, Hand-Over, and Use Guide

## Conclusion
