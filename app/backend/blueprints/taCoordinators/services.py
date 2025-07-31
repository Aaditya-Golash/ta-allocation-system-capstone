ALLOWED_EXTENSIONS = {'csv'}
from flask import current_app, session
from app.models import Course, Term, User, Role, CourseSchedule, TAAssignment, LabSchedule
from app.extensions import db
from datetime import time
import os
import re
import pandas as pd
import secrets
import bleach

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
        # integration is used. For now, placeholder names are inputted as well
        if not user:
            user = User(
                firstname = 'STU PLACEHOLDER NAME',
                lastname = 'STU PLACEHOLDER LASTNAME',
                student_number = identifier,
                email = f"{identifier}@fake.ubc.ca",
                password=secrets.token_urlsafe(32), # generates a random password for the new user. 
                fs_uniquifier = secrets.token_hex(16)
            )
            if role_obj:
                user.roles.append(role_obj)

    else: # otherwise they are identified by a name, in which they are an instructor
        parts = identifier.strip().split()
        first_name = parts[0] if parts else ''
        last_name = " ".join(parts[1:]) if len(parts) > 1 else '_placeholder'

        user = db.session.query(User).join(User.roles).filter(User.firstname==first_name, User.lastname==last_name, Role.name=='instructor').first()

        # since the UBCO instructor emails follow a predictable pattern, this function assigns an email to the user. With UBCO/Workday integration, this can be further improved so that a more complete
        # user can be created.
        if not user:
            user = User(
                firstname = first_name,
                lastname = last_name,
                email = f"{first_name}.{last_name}@fake.ubc.ca",
                password=secrets.token_urlsafe(32),
                fs_uniquifier = secrets.token_hex(16)
            )
            if role_obj:
                user.roles.append(role_obj)
            else:
                raise ValueError("An Instructor role object was not found to create a new Instructor")
            
    cache[identifier] = user
    return user


# Handles parsing and validation of a single CSV row
class CSVDataParser:
    COLUMN_MAP = {
        'discipline': 'discipline',
        'course code': 'course_code',
        'section code': 'section_code',
        'course title': 'title',
        'instructor': 'instructor',
        'days': 'days',
        'times': 'times',
        'assigned tas': 'assigned_tas'
    }

    DISCIPLINE_TO_CATEGORY = {
        'COSC': 'Computer Science',
        'MATH': 'Mathematics',
        'PHYS': 'Physics',
        'STAT': 'Statistics'
    }

    DAY_ABBR_TO_ENUM = {
        'Mon': 'Monday',
        'Tue': 'Tuesday',
        'Wed': 'Wednesday',
        'Thu': 'Thursday',
        'Fri': 'Friday',
        'Sat': 'Saturday',
        'Sun': 'Sunday'
    }

    def __init__(self, row, term_obj, caches):
        self.raw_row = row
        self.term = term_obj
        self.caches = caches
        self.data = self._normalize_row(row)
        self.course = None
        self.schedules = []
        self.ta_assignments = []


    def _normalize_row(self, row):
        normalized_data = {}
        for key, value in row.items():
            clean_key = str(key).strip().lower()
            if clean_key in self.COLUMN_MAP:
                normalized_data[self.COLUMN_MAP[clean_key]] = str(value).strip()
        return normalized_data
    
    def parse(self):
        try:
            self._create_course()
            if not self.course:
                return
            
            self._parse_schedules()
            self._parse_ta_assignments()
        except Exception as e:
            raise

    def _create_course(self):
        raw_discipline = self.data.get('discipline')
        course_code = self.data.get('course_code')
        section = self.data.get('section_code')

        if not all([raw_discipline, course_code, section]):
            raise ValueError("Missing required fields: Discipline, Course Code, or Section Code.")
        

        cleaned_discipline = raw_discipline.split('_')[0]
        full_course_code = f"{cleaned_discipline}{course_code}"

        parent_course_key = (full_course_code, self.term.code)
        specific_section_key = (full_course_code, self.term.code, section)

        is_main_course = section.isdigit()
        is_lab_or_tut = section.upper().startswith(('L', 'T'))
        is_xm_section = section.upper().startswith('XM')

        if is_main_course:
            if specific_section_key in self.caches['existing_courses']:
                self.course = None
                return
            
            title = bleach.clean(self.data.get('title', ''))
            category = CSVDataParser.DISCIPLINE_TO_CATEGORY.get(cleaned_discipline)
            if not category:
                raise ValueError(f"Unkown discipline code '{cleaned_discipline}'.")
        
            instructor_name = self.data.get('instructor')
            instructor_role = self.caches['roles'].get('instructor')
            instructor_obj = get_or_create_user(
                instructor_name, by_student_number=False, role_obj=instructor_role, cache=self.caches['users']
            )

            self.course = Course(
                course_code=full_course_code,
                section=section,
                title=title,
                term=self.term.code,
                instructor=instructor_obj,
                category=category,
                is_active=True
            )
            self.caches['new_objects'].append(self.course)
            self.caches['existing_courses'].add(specific_section_key)

            if parent_course_key not in self.caches['parent_courses']:
                self.caches['parent_courses'][parent_course_key] = self.course

        elif is_lab_or_tut or is_xm_section:
            parent_course = self.caches['parent_courses'].get(parent_course_key)
            if not parent_course:
                raise ValueError(f"Could not find a main course section for '{full_course_code} to link to section '{section}' to, Please ensure sure main course sections (001, 002) appear before labs or tutorials in the CSV.")
            self.course = parent_course
        else:
            raise ValueError(f"Unknown section format: '{section}'. Expected a numeric section, or one starting with L, T, or XM")
            

    def _parse_schedules(self):
        days_str = self.data.get('days', '')
        times_str = self.data.get('times', '')
        section = self.data.get('section_code', '').upper()

        if not days_str or not times_str or section.startswith('XM'):
            return
        
        start_time, end_time = parse_time_range(times_str)
        days_list = re.findall(r'(Mon|Tue|Wed|Thu|Fri|Sat|Sun)', days_str, re.IGNORECASE)

        is_lab_or_tut = section.startswith('L') or section.startswith('T')

        for day_abbr in days_list:

            day_enum_value = CSVDataParser.DAY_ABBR_TO_ENUM.get(day_abbr.capitalize())
            if not day_enum_value:
                raise ValueError(f"Invalid day abbreviation '{day_abbr}'.")
            
            if(is_lab_or_tut):
                schedule = LabSchedule(
                    course = self.course,
                    section = section,
                    day_of_week=day_enum_value,
                    start_time=start_time,
                    end_time=end_time,
                    term_code=self.term.code
                )
            else:
                schedule = CourseSchedule(
                    course = self.course,
                    day_of_week=day_enum_value,
                    start_time=start_time,
                    end_time=end_time
                )
            self.schedules.append(schedule)
            self.caches['new_objects'].append(schedule)

    def _parse_ta_assignments(self):
        ta_str = self.data.get('assigned_tas', '')
        if not ta_str:
            return
        
        section = self.data.get('section_code', '').upper()
        is_lab_or_tut = section.startswith(('L', 'T'))
        
        ta_ids = re.findall(r'(\d{8})', ta_str)
        if not ta_ids and ta_str.strip() not in ['()', '']:
            raise ValueError(f"Could not parse TA list: '{ta_str}'. Expected format like '(12345678|87654321)'.")
        
        ta_role = self.caches['roles'].get('student')
        if not ta_role:
            raise ValueError("System setup error: student role not found in database.")

        for student_number in ta_ids:
            ta_user_obj = get_or_create_user(
                student_number, by_student_number=True, role_obj=ta_role, cache=self.caches['users']
            )

            assignment_args = {
                'student': ta_user_obj,
                'course': self.course,
                'assignment_start_date': self.term.start_date,
                'assignment_end_date': self.term.end_date,
                'staff_email': ta_user_obj.email,
                'is_active': self.course.is_active,
                'status': 'Accepted'
            }

            if is_lab_or_tut:
                assignment_args['lab_section'] = section

            assignment = TAAssignment(**assignment_args)
            self.caches['new_objects'].append(assignment)


# this function orchestrates the entire CSV import by using CSVDataParser on each row
def import_courses_from_csv(filepath, term_code):
    term_obj = Term.query.get(term_code)
    if not term_obj:
        raise ValueError(f"Selected term (Code: {term_code}) not found.")
    
    try:
        data = pd.read_csv(filepath, keep_default_na=False, dtype=str, encoding='utf-8-sig')

        original_columns = list(data.columns)
        data.columns = [c.lower().strip() for c in original_columns]

        required_cols = ['discipline', 'course code', 'section code']
        missing_cols = [col for col in required_cols if col not in data.columns]

        if missing_cols:
            raise ValueError(f"CSV file is missing required columns: {missing_cols}. Please check the file headers.")
        data = data.sort_values(by=required_cols).reset_index(drop=True)
    except Exception as e:
        raise ValueError(f"Could not parse the CSV file: {e}")
    
    # this is a super duper helpful list of caches for the importer. Rather than constantly querying the database, this imports all the relevant info from the database
    # into cache and checks the cache. This has a high up-front cost, but will save resources on large imports. It also makes sure that the database resources are accessed
    # minimally (once at startup), so it saves A LOT of database queries, which are very resource intensive
    caches = {
        'existing_courses': set(),
        'users': {u.student_number: u for u in User.query.filter(User.student_number.isnot(None))},
        'roles': {r.name: r for r in Role.query.all()},
        'new_objects': [],
        'parent_courses': {}
    }
    name_cache = {f"{u.firstname} {u.lastname}": u for u in User.query.filter(User.student_number.is_(None))}
    caches['users'].update(name_cache)

    existing_db_courses = Course.query.filter_by(term=term_code).all()

    for course in existing_db_courses:
        specific_section_key = (course.course_code, course.term, course.section)
        caches['existing_courses'].add(specific_section_key
                                       )
        parent_key = (course.course_code, course.term)
        if parent_key not in caches['parent_courses']:
            caches['parent_courses'][parent_key] = course

    for index, row in data.iterrows():
        try:
            parser = CSVDataParser(row, term_obj, caches)
            parser.parse()
        except ValueError as e:
            raise ValueError(f"Error on CSV row {index + 2}: {e}")
        
    if not caches['new_objects']:
        return
    
    try:
        db.session.add_all(caches['new_objects'])
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        raise ValueError(f"Database error during final save: {e}")