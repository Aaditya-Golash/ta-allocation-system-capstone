import os
from flask import current_app
from werkzeug.utils import secure_filename
from app.models import StudentProfile, LabSchedule, Term, TAAssignment, User, StudentDepartmentPreference, StudentSchedule, AssignmentStatus
from app.extensions import db
from datetime import datetime, timedelta, date
import json
from sqlalchemy import tuple_

def _get_transcripts_dir():
    """
    Ensure and return the transcripts upload directory path.
    """
    dir_path = os.path.join(current_app.root_path, 'static', 'uploads', 'transcripts')
    os.makedirs(dir_path, exist_ok=True)
    return dir_path


def get_student_profile(user_id):
    """
    Retrieve the StudentProfile record for the given user_id and their availability.
    """
    profile = StudentProfile.query.filter_by(user_id=user_id).first()
    availability = StudentSchedule.query.filter_by(student_id=user_id).all()
    return profile, availability


def get_student_availability(user_id):
    availability = StudentSchedule.query.filter_by(student_id=user_id).all()
    availability_dict = {}
    for sched in availability:
        day = sched.day_of_week.lower()
        current = sched.start_time
        slot_key = f"{day}_{current.strftime('%-I:%M %p')}"
        availability_dict[slot_key] = True

    return availability_dict


def get_student_assignment(user_id):
    assignments = TAAssignment.query.filter_by(student_id=user_id, status=AssignmentStatus.Accepted).all()
    pairs = [(a.course_id, a.lab_section) for a in assignments]
    lab_times = LabSchedule.query.filter(
        tuple_(LabSchedule.course_id, LabSchedule.section).in_(pairs)
    ).all()
    assignment_list = []
    for t in lab_times:
        time_str = t.start_time.strftime('%-I:%M %p')
        day_str = t.day_of_week.name.lower()
        slot_key = f"{day_str}_{time_str}"
        assignment_list.append({
            'course_title': t.course.title,
            'section': t.section,
            'time': slot_key
        })
    return assignment_list

def save_student_profile(user_id, form_data, transcript_file=None):
    """
    Upsert StudentProfile and save transcript file if provided.
    form_data: dict from build_profile form
    transcript_file: optional FileStorage for 'transcript_upload'
    """
    # Ensure preferences are unique
    prefs = [
        form_data.get('first_preference'),
        form_data.get('second_preference'),
        form_data.get('third_preference')
    ]
    if len(set(p for p in prefs if p)) != len([p for p in prefs if p]):
        raise ValueError("Duplicate course preferences selected.")
    
    current_app.logger.info(f"Form data received for user {user_id}: {form_data}")

    profile, _ = get_student_profile(user_id)
    if not profile:
        profile = StudentProfile(user_id=user_id)
        db.session.add(profile)

    # Personal & Academic
    profile.name             = form_data.get('name', f"User_{user_id}")
    profile.student_number   = form_data.get('student_number', '')
    profile.employee_id      = form_data.get('employee_id')
    profile.year_of_study    = form_data.get('year_of_study')
    profile.program          = form_data.get('program')
    profile.degree           = form_data.get('degree')
    profile.faculty          = form_data.get('faculty')

    # Experience & Skills
    profile.ta_experience = {
        "details": form_data.get('previous_ta_experience', '')
    }

    skills_raw = form_data.get('skills_qualifications') or ''
    skills_list = []
    seen = set()

    for s in skills_raw.split(','):
        skill = s.strip()
        if skill and skill.lower() not in seen:
            skills_list.append(skill)
            seen.add(skill.lower())

    profile.skill = {"programming": skills_list}

    # Ranked Preferences (JSON blob for backward compatibility)
    profile.course_pref = {
        'first': form_data.get('first_preference', ''),
        'second': form_data.get('second_preference', ''),
        'third': form_data.get('third_preference', '')
    }

    # ----- NEW: Persist Department Preferences -----
    # Remove any existing preferences for this student
    StudentDepartmentPreference.query.filter_by(student_id=user_id).delete()

    # Create a ranked entry for each non-empty preference
    dept_prefs = [
        form_data.get('first_preference'),
        form_data.get('second_preference'),
        form_data.get('third_preference')
    ]
    for rank, dept_code in enumerate(dept_prefs, start=1):
        if dept_code:
            new_pref = StudentDepartmentPreference(
                student_id=user_id,
                department_code=dept_code,
                rank=rank
            )
            db.session.add(new_pref)
    # -------------------------------------------------

    # Application Info
    profile.application_info = {
        'position_type': form_data.get('position_type', ''),
        'term_applying': form_data.get('term_applying', ''),
        'hours_per_week': form_data.get('hours_per_week', ''),
        'resides_in_kelowna': form_data.get('resides_in_kelowna', ''),
        'residence_status': form_data.get('residence_status', ''),
        'full_time_student': form_data.get('full_time_student', ''),
        'other_positions': form_data.get('other_positions', ''),
        'other_positions_description': form_data.get('other_positions_description', '')
    }

    # Availability Calendar
    availability_str = form_data.get('availability_data', '{}')
    try:
        profile.availability = json.loads(availability_str)
    except (json.JSONDecodeError, TypeError):
        current_app.logger.warning(f"Invalid availability_data for user {user_id}: {availability_str}")
        profile.availability = {}

    # Final Exam (safe handling)
    exam_json_str = form_data.get('exam_availability_data', '[]').strip()
    try:
        exam_days = json.loads(exam_json_str)
        if not isinstance(exam_days, list):
            raise ValueError
    except (json.JSONDecodeError, ValueError):
        exam_days = []

    # Store short summary in final_exam_avail (safe for VARCHAR)
    profile.final_exam_avail = f"{len(exam_days)} days selected" if exam_days else ""
    # Store full list in exam_details
    profile.exam_details = json.dumps(exam_days)

    # Handle Transcript Upload
    if transcript_file and transcript_file.filename:
        transcripts_dir = _get_transcripts_dir()
        filename = secure_filename(transcript_file.filename)
        save_path = os.path.join(transcripts_dir, f"user_{user_id}_{filename}")
        transcript_file.save(save_path)
        profile.transcript_filename = os.path.basename(save_path)
        
    # Sync basic User fields
    user = User.query.get(user_id)
    if user:
        new_email = form_data.get("email")
        if new_email and new_email != user.email:
            user.email = new_email

        full_name = form_data.get("name")
        if full_name:
            parts = full_name.strip().split(" ", 1)
            user.firstname = parts[0]
            user.lastname = parts[1] if len(parts) > 1 else ""

        if form_data.get("student_number"):
            user.student_number = form_data["student_number"]

    db.session.commit()
    return profile



def parse_time_string(time_str):
    return datetime.strptime(time_str.strip(), '%I:%M %p').time()

def save_student_availability(user_id, availability_data):
    # Remove existing schedules for this user first (to avoid duplicates)
    StudentSchedule.query.filter_by(student_id=user_id).delete()

    for slot_key in availability_data.keys():
        try:
            day, time_str = slot_key.split('_', 1)
            start_time = parse_time_string(time_str)
            # Assuming a 30-minute slot duration, adjust as needed:
            end_time = (datetime.combine(date.today(), start_time) + timedelta(hours=1)).time()

            schedule = StudentSchedule(
                student_id=user_id,
                day_of_week=day.capitalize(),
                start_time=start_time,
                end_time=end_time,
            )
            db.session.add(schedule)
        except Exception as e:
            # optionally log error, skip bad keys
            continue

    db.session.commit()

def get_all_terms():
    """
    Retrieve a list of distinct academic terms from the Course table.
    """
    term = Term.query.filter_by(is_active=True).all()
    return term if term else None
