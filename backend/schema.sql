CREATE DATABASE IF NOT EXISTS ta_allocation;
USE ta_allocation;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cwl VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    firstname VARCHAR(100) NOT NULL,
    lastname VARCHAR(100) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    student_number VARCHAR(20) DEFAULT NULL,
    student_program VARCHAR(100) DEFAULT NULL,
    student_year INT DEFAULT NULL,
    student_academic_record_url VARCHAR(255) DEFAULT NULL,
    student_schedule_url VARCHAR(255) DEFAULT NULL,
    profile_picture_url VARCHAR(255) DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_code VARCHAR(100) NOT NULL,
    title VARCHAR(255),
    term VARCHAR(50),
    instructor_id INT DEFAULT NULL,
    category VARCHAR(50),
    coordinator_id INT DEFAULT NULL,
    UNIQUE (course_code, term),
    FOREIGN KEY (instructor_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX (instructor_id)
);

CREATE TABLE IF NOT EXISTS course_schedule (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT NOT NULL,
    day_of_week ENUM('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday') NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    INDEX (course_id)
);

CREATE TABLE IF NOT EXISTS ta_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    instructor_id INT DEFAULT NULL,
    course_id INT NOT NULL,
    status ENUM('Pending', 'In Progress', 'Filled') DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
	FOREIGN KEY (instructor_id) REFERENCES users(id) ON DELETE SET NULL,    
	INDEX (course_id),
    INDEX (instructor_id)
);

CREATE TABLE IF NOT EXISTS instructor_request_questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    question_text TEXT NOT NULL,
    question_type ENUM('radio', 'checkbox', 'text', 'dropdown', 'number') NOT NULL,
    is_required BOOLEAN DEFAULT TRUE,
    order_index INT NOT NULL,
    choices TEXT DEFAULT NULL
);

CREATE TABLE IF NOT EXISTS instructor_request_responses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    request_id INT NOT NULL,
    r_question_id INT NOT NULL,
    r_responses_details JSON DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (request_id) REFERENCES ta_requests(id) ON DELETE CASCADE,
	FOREIGN KEY (r_question_id) REFERENCES instructor_request_questions(id) ON DELETE CASCADE,
    INDEX (request_id),
    INDEX (r_question_id)
);

CREATE TABLE IF NOT EXISTS roles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    role_name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS user_roles (
    user_id INT NOT NULL,
    role_id INT NOT NULL,
    PRIMARY KEY (user_id, role_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
	FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE,
    INDEX (user_id),
    INDEX (role_id)
);

CREATE TABLE IF NOT EXISTS ta_applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    application_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status ENUM('Pending', 'Rejected', 'Hired') DEFAULT 'Pending',
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
	FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    INDEX (student_id),
    INDEX (course_id)
);

CREATE TABLE IF NOT EXISTS ta_assignments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    scheduler_id INT DEFAULT NULL,
    admin_id INT DEFAULT NULL,
    staff_email VARCHAR(100) NOT NULL,
    assignment_start_date DATE NOT NULL,
    assignment_end_date DATE NOT NULL,
    lab_section VARCHAR(50) DEFAULT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    auto_expire BOOLEAN DEFAULT FALSE,
    expired_by_admin BOOLEAN DEFAULT FALSE,
    status ENUM('Pending', 'Accepted', 'Declined') DEFAULT 'Pending',
    assigned_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
	FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
	FOREIGN KEY (scheduler_id) REFERENCES users(id) ON DELETE SET NULL,
	FOREIGN KEY (admin_id) REFERENCES users(id) ON DELETE SET NULL,
	INDEX (student_id),
    INDEX (course_id),
    INDEX (scheduler_id),
    INDEX (admin_id)
);

CREATE TABLE IF NOT EXISTS instructor_review_questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    question_text TEXT NOT NULL,
    question_type ENUM('radio', 'checkbox', 'text', 'dropdown', 'number') NOT NULL,
    is_required BOOLEAN DEFAULT TRUE,
    order_index INT NOT NULL,
    choices TEXT DEFAULT NULL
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
    review_details JSON DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ta_assignment_id) REFERENCES ta_assignments(id) ON DELETE CASCADE,
	FOREIGN KEY (reviewer_id) REFERENCES users(id) ON DELETE SET NULL,
	FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
	FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    INDEX (ta_assignment_id),
    INDEX (reviewer_id),
    INDEX (student_id),
    INDEX (course_id)
);

CREATE TABLE IF NOT EXISTS student_application_questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    question_text TEXT NOT NULL,
    question_type ENUM('radio', 'checkbox', 'text', 'dropdown', 'number') NOT NULL,
    is_required BOOLEAN DEFAULT TRUE,
    order_index INT NOT NULL,
    choices TEXT DEFAULT NULL
);


CREATE TABLE IF NOT EXISTS student_application_responses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    s_question_id INT NOT NULL,
    student_id INT NOT NULL,
    s_responses_details JSON DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
	FOREIGN KEY (s_question_id) REFERENCES student_application_questions(id) ON DELETE CASCADE,
    INDEX (s_question_id),
    INDEX (student_id)
);

CREATE TABLE IF NOT EXISTS dates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    academic_start DATE,
    academic_end DATE,
    application_start DATE,
    application_end DATE,
    coordinator_id INT DEFAULT NULL,
    FOREIGN KEY (coordinator_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS student_profile (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    ta_experience JSON,
    skill JSON,
    course_pref JSON,
    application_info JSON,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE);

CREATE TABLE IF NOT EXISTS student_availability (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    day_of_week ENUM('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday') NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE export_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    export_type ENUM('CSV', 'PDF') NOT NULL,
    file_data LONGBLOB NOT NULL,     
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    generated_by INT,
    FOREIGN KEY (generated_by) REFERENCES users(id) ON DELETE SET NULL);



INSERT INTO roles (role_name) VALUES
('student'),
('instructor'),
('scheduler'),
('admin');

INSERT INTO users (cwl, email, role, firstname, lastname, password_hash, profile_picture_url) VALUES
('student1', 'abc@gmail.com', 'student', 'Student', 'One', 'dummyhash1', NULL),
('instructor1', 'def@gmail.com', 'instructor', 'Instructor', 'One', 'dummyhash2', NULL),
('scheduler1', 'ghi@gmail.com', 'scheduler', 'Scheduler', 'One', 'dummyhash3', NULL),
('admin1', 'jkl@gmail.com', 'admin', 'Admin', 'One', 'dummyhash4', NULL);

INSERT INTO courses (course_code, title, term, instructor_id, category) VALUES
('COSC101', 'Intro to Programming', '2025F', 2, 'Computer Science'),
('COSC222', 'Data Structures', '2025F', 2, 'Computer Science'),
('COSC304', 'Intro to Databases', '2025F', 2, 'Computer Science');

INSERT INTO instructor_request_questions (question_text, question_type, is_required, order_index, choices) VALUES
('Course', 'dropdown', TRUE, 1, NULL), -- Choices will be populated dynamically based on courses the instructor teaches
('Number of Teaching Assistant Requested', 'text', TRUE, 2, NULL),
('Minimum Grade Point Average', 'text', TRUE, 3, NULL),
('Does the student need to have taken the course before', 'radio', TRUE, 4, 'Yes, No'),
('Minimum Grade in This Course', 'dropdown', TRUE, 5, '95%, 90%, 85%, 80%, 75%, 70%, 65%'),
('How recently should the TA have taken this course?', 'dropdown', TRUE, 6, 'This term, Last term, Within the last year, More than a year ago'),
('Required Academic Level:', 'dropdown', TRUE, 7, 'Undergraduate, Master''s, PhD'),
('Is previous TA Experience Preferred?', 'radio', TRUE, 8, 'Yes, No'),
('Specific students you would like to request:', 'text', TRUE, 9, NULL),
('Minimum TA Rating:', 'dropdown', FALSE, 10, '5, 4, 3, 2, 1'),
('Preferred TA Roles:', 'checkbox', TRUE, 11, 'Lab Support, Office Hours, Leading Tutorials,  Grading');


INSERT INTO student_application_questions (question_text, question_type, is_required, order_index, choices) VALUES
('Student ID:', 'text', FALSE, 1, NULL),
('Employee ID:', 'text', FALSE, 2, NULL),
('Degree Program', 'text', TRUE, 3, NULL),
('Degree currently in progress', 'radio', TRUE, 4, 'BSc or BA, MSc, PhD, Other'),
('Year of Degree start?', 'number', TRUE, 5, NULL),
('What is your home faculty?', 'radio', TRUE, 6, 'Faculty of Science, Faculty of Arts, School of Engineering, Other'),
('Which position are you applying for?', 'radio', TRUE, 7, 'Undergraduate Teaching Assistant (BA, BSc, etc.), Graduate Teaching Assistant 2 (Master''s student), Graduate Teaching Assistant 1 (PhD. student)'),
('Have you applied, or accepted offers, for other student position?\\n(i.e. Co-Op, Research Assistant, SL leader, Student Learning Hub Tutor, Workstudy, etc.)', 'radio', TRUE, 8, 'Yes, No'),
('Please indicate the expected average number of hours per week you will be working ', 'radio', FALSE, 9, '4-6 hours on average per week, 6-8 hours on average per week, 8-10 hours on average per week, 10-12 hours on average per week, 12 hours on average per week'),
('Are you a Canadian citizen or permanent resident?', 'radio', TRUE, 10, 'Yes - Canadian Citizen, Yes - Permanent Resident, No - International Student'),
('Will you be residing in Kelowna during the terms in which you are applying for a TAship?', 'radio', TRUE, 11, 'Yes, No'),
('If you are a graduate student, please list your graduate supervisor.', 'text', FALSE, 12, NULL),
('Will you be enrolled as a full time student in the terms you are applying for?', 'radio', TRUE, 13, 'Yes, No'),
('Have you been a TA in our department before?', 'radio', TRUE, 14, 'Yes, No');

INSERT INTO instructor_review_questions (question_text, question_type, is_required, order_index, choices) VALUES
('The TA met their responsibilities in a timely manner.', 'radio', TRUE, 1, 'Strongly Agree, Agree, Neutral, Disagree, Strongly Disagree'),
('The TA demonstrated a strong understanding of the course material.', 'radio', TRUE, 2, 'Strongly Agree, Agree, Neutral, Disagree, Strongly Disagree'),
('The TA communicated professionally with both students and instructors.', 'radio', TRUE, 3, 'Strongly Agree, Agree, Neutral, Disagree, Strongly Disagree'),
('I would recommend this TA for future appointments.', 'radio', TRUE, 4, 'Strongly Agree, Agree, Neutral, Disagree, Strongly Disagree'),
('The TA handled student interactions appropriately.', 'radio', TRUE, 5, 'Strongly Agree, Agree, Neutral, Disagree, Strongly Disagree');