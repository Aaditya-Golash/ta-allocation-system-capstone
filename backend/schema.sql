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
    reviewer_id INT,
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
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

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
    FOREIGN KEY (generated_by) REFERENCES users(id) ON DELETE SET NULL
);

INSERT INTO roles (role_name) VALUES
('student'),
('instructor'),
('scheduler'),
('admin');

INSERT INTO users (cwl, email, firstname, lastname, password_hash, profile_picture_url) VALUES
('student1', 'abc@gmail.com', 'Student', 'One', 'dummyhash1', NULL),
('instructor1', 'def@gmail.com', 'Instructor', 'One', 'dummyhash2', NULL),
('scheduler1', 'ghi@gmail.com', 'Scheduler', 'One', 'dummyhash3', NULL),
('admin1', 'jkl@gmail.com', 'Admin', 'One', 'dummyhash4', NULL);

INSERT INTO user_roles (user_id, role_id) VALUES
(1, 1),
(2, 2),
(3, 3),
(4, 4);
