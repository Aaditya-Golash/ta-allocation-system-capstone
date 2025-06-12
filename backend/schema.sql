CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cwl VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    profile_picture_url VARCHAR(255) DEFAULT NULL
);

CREATE TABLE IF NOT EXISTS courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_code VARCHAR(100) NOT NULL,
    title VARCHAR(255),
    term VARCHAR(50),
    instructor_id INT NOT NULL,
    category VARCHAR(50),
    FOREIGN KEY (instructor_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS ta_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    instructor_id INT NOT NULL,
    course_id INT NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    FOREIGN KEY (course_id) REFERENCES courses(id),
    FOREIGN KEY (instructor_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS requests_questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    question_text TEXT NOT NULL,
    question_type VARCHAR(50) NOT NULL,
    is_required BOOLEAN DEFAULT TRUE,
    order_index INT NOT NULL
);

CREATE TABLE IF NOT EXISTS requests_responses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    request_id INT NOT NULL,
    r_question_id INT NOT NULL,
    response_text TEXT,
    FOREIGN KEY (request_id) REFERENCES ta_requests(id),
    FOREIGN KEY (r_question_id) REFERENCES requests_questions(id)
);

CREATE TABLE IF NOT EXISTS roles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    role_name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS user_roles (
    user_id INT NOT NULL,
    role_id INT NOT NULL,
    PRIMARY KEY (user_id, role_id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (role_id) REFERENCES roles(id)
);

CREATE TABLE IF NOT EXISTS ta_applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    application_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'pending',
    FOREIGN KEY (student_id) REFERENCES users(id),
    FOREIGN KEY (course_id) REFERENCES courses(id)
);

CREATE TABLE IF NOT EXISTS ta_assignments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    scheduler_id INT NOT NULL,
    admin_id INT NOT NULL,
    staff_email VARCHAR(100) NOT NULL,
    assignment_start_date DATE NOT NULL,
    assignment_end_date DATE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    auto_expire BOOLEAN DEFAULT FALSE,
    expired_by_admin BOOLEAN DEFAULT FALSE,
    assigned_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES users(id),
    FOREIGN KEY (course_id) REFERENCES courses(id),
    FOREIGN KEY (scheduler_id) REFERENCES users(id),
    FOREIGN KEY (admin_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS ta_reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    ta_assignment_id INT NOT NULL,
    reviewer_id INT NOT NULL,
    action VARCHAR(20) NOT NULL,
    content TEXT,
    review_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    rating INT CHECK (rating >= 1 AND rating <= 5),
    FOREIGN KEY (ta_assignment_id) REFERENCES ta_assignments(id),
    FOREIGN KEY (reviewer_id) REFERENCES users(id),
    FOREIGN KEY (student_id) REFERENCES users(id),
    FOREIGN KEY (course_id) REFERENCES courses(id)
);

CREATE TABLE IF NOT EXISTS application_questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT NOT NULL,
    question_text TEXT NOT NULL,
    question_type VARCHAR(50) NOT NULL,
    is_required BOOLEAN DEFAULT TRUE,
    order_index INT NOT NULL,
    FOREIGN KEY (course_id) REFERENCES courses(id)
);

CREATE TABLE IF NOT EXISTS application_responses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    application_id INT NOT NULL,
    a_question_id INT NOT NULL,
    response_text TEXT,
    FOREIGN KEY (application_id) REFERENCES ta_applications(id),
    FOREIGN KEY (a_question_id) REFERENCES application_questions(id)
);


INSERT INTO roles (role_name) VALUES
('student'),
('instructor'),
('scheduler'),
('admin');

INSERT INTO users (cwl, email, name, profile_picture_url) VALUES
('student1', 'abc@gmail.com', 'Student One', NULL),
('instructor1', 'def@gmail.com', 'Instructor One', NULL),
('scheduler1', 'ghi@gmail.com', 'Scheduler One', NULL),
('admin1', 'jkl@gmail.com', 'Admin One', NULL);

INSERT INTO courses (course_code, title, term, instructor_id, category) VALUES
('COSC101', 'Intro to Programming', '2025F', 2, 'Computer Science'),
('COSC222', 'Data Structures', '2025F', 2, 'Computer Science'),
('COSC304', 'Intro to Databases', '2025F', 2, 'Computer Science');

INSERT INTO requests_questions (question_text, question_type, is_required, order_index) VALUES
('Course', 'dropdown', TRUE, 1),
('Number of Teaching Assistant Requested', 'text', TRUE, 2),
('Minimum Grade Point Average', 'text', TRUE, 3),
('Does the student need to have taken the course before', 'radio', TRUE, 4),
('Minimum Grade in This Course', 'dropdown', TRUE, 5),
('How recently should the TA have taken this course?', 'dropdown', TRUE, 6),
('Required Academic Level:', 'dropdown', TRUE, 7),
('Is previous TA Experience Preferred?', 'radio', TRUE, 8),
('Specific students you would like to request:', 'text', TRUE, 9),
('Minimum TA Rating:', 'dropdown', FALSE, 10),
('Preferred TA Roles:', 'checkbox', TRUE, 11);

