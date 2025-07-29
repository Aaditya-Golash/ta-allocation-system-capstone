ALLOWED_EXTENSIONS = {'csv'}
from flask import current_app, session
from app.models import Course, Term, User, UserRole, Role
from app.extensions import db
from datetime import time
import os
import re
import pandas as pd
import secrets

# helper function checks if the file is of an allowed extension type
# expects a file name
# returns True or False 
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# helper function that cleans up the temporary file from the uploads folder
# expects the filename of the file uploaded
# does not have a return, instead it only deletes the file from the uploads folder
def cleanup_temp_file(filename):
    if not filename:
        return
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
    except OSError as e:
        print(f"Error deleting file {filepath}: {e}")


# helper function that parses the CSV string "Times" column into two time objects
# expected format for time_str: "5:00 p.m. - 6:00 p.m." or "11:00 a.m. - 12:30 p.m."
# returns (start_time, end_time) or raises ValueError
def parse_time_range(time_str):
    if not isinstance(time_str, str) or '-' not in time_str:
        raise ValueError(f"Invalid input: '{time_str}'. Expected format like 'HH:MM a.m./p.m. - HH:MM a.m./p.m.'.")

    try: 

        sanitized_time_str = time_str.replace('.', '')

        start_str, end_str = [s.strip() for s in sanitized_time_str.split('-')]

        start_has_ampm = bool(re.search(r'(am|pm)', start_str, re.IGNORECASE))
        end_has_ampm = bool(re.search(r'(am|pm)', end_str, re.IGNORECASE))

        if not (start_has_ampm and end_has_ampm):
            raise ValueError("Both start and end times must have an 'a.m.' or 'p.m.'")

        def convert_to_time(s):
            return pd.to_datetime(s, format='%I:%M %p').time()
        
        
        start_time = convert_to_time(start_str)
        end_time = convert_to_time(end_str)
        
        return start_time, end_time
    
    except Exception as e:
        raise ValueError(f"Could not parse time range '{time_str}'. Please check format. Original error: {e}")

# helper function that gets a user. If that user does not exist, it will create that user and then return that new user
# expects either a name (if it is an instructor) or an id (if it is a student)
# returns the User object
def get_or_create_user(identifier, by_student_number, role_obj, cache):
    if not identifier:
        return None
    
    if identifier in cache:
        return cache[identifier]
    
    user = None

    if by_student_number: # if the user is identified by a student number, they are a student
        user = User.query.filter_by(student_number=str(identifier)).first()

        # currently do not have access to Workday or UBCO records, so it is difficult to grab info about the user from just their student number. The admin can change their email, and the user can 
        # change their own password once the email is in the system, so this does not create a user that cannot be accessed. This would be a good place for improvement in the future if Workday/UBCO
        # integration is used
        if not user:
            user = User(
                by_student_number = identifier,
                fs_uniquifier = secrets.token_hex(16)
            )
            if role_obj:
                user.roles.append(role_obj)

    else: # otherwise they are identified by a name, in which they are an instructor
        parts = identifier.strip().split()
        first_name = parts[0] if parts else ''
        last_name = " ".join(parts[1:]) if len(parts) > 1 else '_placeholder'

        user = session.query(User).join(User.roles).filter(User.firstname==first_name, User.lastname==last_name, Role.name=='instructor').first()

        # since the UBCO instructor emails follow a predictable pattern, this function assigns an email to the user. With UBCO/Workday integration, this can be further improved so that a more complete
        # user can be created.
        if not user:
            user = User(
                firstname = first_name,
                lastname = last_name,
                email = first_name + '.' + last_name + '@ubc.ca',
                fs_uniquifier = secrets.token_hex(16)
            )
            if role_obj:
                user.roles.append(role_obj)
            else:
                raise ValueError("An Instructor role object was not found to create a new Instructor")
            
    cache[identifier] = user
    return user











# This function is responsible for sanitizing and uploading the data from the csv into the database. 
# Calls on other functions to sanitize and getting the proper formatting
def parse_csv_and_insert(filepath):
    term_id = session.get('term_id')
    if not term_id:
        raise ValueError("Session expired or term was not selected. Please try again.")
    
    term_obj = Term.query.get(term_id)
    if not term_obj:
        raise ValueError(f"Term {term_id} not found. Please create term before creating courses for that term.")
    
    try:
        data = pd.read_csv(filepath)
    except Exception as e:
        raise ValueError(f"Could not parse the CSV file: {e}")
    
    existing_courses = {
        (course.course_code, course.title, course.section)
        for course in Course.session.query(Course.term==term_id)
    }

    existing_instructors = {u.name: u for u in User.query.join(User.roles).filter(Role.name =='instructor')}
    instructor_role = Role.query.filter_by(name='instructor').first()

    if not instructor_role:
        raise ValueError("System error: instructor role not found")

    courses_to_add = []

    for index, row in data.iterrows():
        try:
            course_obj = parse_course_row(
                row,
                term_obj, 
                existing_courses,
                existing_instructors,
                instructor_role
            )
            if course_obj:
                courses_to_add.append(course_obj)
        except ValueError as e:
            raise ValueError(f"Error on CSV row {index + 2}: {e}")
    
    if not courses_to_add:
        return
    
    try:
        db.session.add_all(courses_to_add)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        raise ValueError(f"Database error during final save: {e}")
    

def parse_course_row(row, term_obj, existing_courses, existing_instructors, instructor_role):
    discipline = str(row.get('Discipline', '')).strip()
    course_code = str(row.get('Course Code', '')).strip()
    section_code = str(row.get('Section Code', '')).strip()
    course_title = str(row.get('Course Title', '')).strip()
    instructor_name = str(row.get('Instructor', '')).strip()

    course_code_final = discipline + course_code

    if not all(discipline, course_code, section_code, course_title):
        raise ValueError("One or more rquired fields (Discipline, Code, Section, Title) are missing.")
    
    course_identifier = (course_code_final, course_code, section_code)

    