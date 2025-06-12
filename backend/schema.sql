CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    cwl VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE
    name VARCHAR(100) NOT NULL,
    profile_picture_url VARCHAR(255) DEFAULT NULL,
);

CREATE TABLE IF NOT EXISTS courses (
    id INT PRIMARY KEY AUTO_INCREMENT,
    course_code VARCHAR(100) NOT NULL,
    title VARCHAR(255),
    term VARCHAR(50),
    instructor_id INT NOT NULL,
    category VARCHAR(50),
    FOREIGN KEY (instructor_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS ta_requests (
    id INT PRIMARY KEY AUTO_INCREMENT,
    instructor_id INT NOT NULL,
    course_id INT NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    FOREIGN KEY (course_id) REFERENCES courses(id)
    FOREIGN KEY (instructor_id) REFERENCES users(id)
);
