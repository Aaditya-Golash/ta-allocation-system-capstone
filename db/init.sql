CREATE TABLE tas (
                     id INT AUTO_INCREMENT PRIMARY KEY,
                     name VARCHAR(100),
                     email VARCHAR(100),
                     course_assigned VARCHAR(100)
);

INSERT INTO tas (name, email, course_assigned)
VALUES
    ('Gabriel Matuoca', 'gabematu@gmail.com', 'COSC 499'),
    ('Bob Brown', 'bob@example.com', 'COSC 111');