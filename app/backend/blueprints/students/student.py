from flask import Blueprint, redirect, render_template, request, url_for, abort, session, flash
from flask_login import login_required
from flask_security import auth_required, current_user
from app.models import (
    ApplicationStatus, AssignmentStatus, Course, DayOfWeek, LabSchedule,
    StudentAvailability, TAApplication, TAAssignment, User, TARequest,
    InstructorRequestResponse, InstructorRequestQuestion, StudentSchedule, Notification, ActionType
)
from app.extensions import db
from sqlalchemy.orm import aliased
from datetime import datetime, timedelta,date
import json, re
from app.backend.notifications_service import notify_user
import json
from app.backend.blueprints.students.services import (
    get_student_profile, save_student_profile, save_student_availability, get_all_terms
)
from app.backend.blueprints.admin.admin import log_action
from datetime import datetime
from zoneinfo import ZoneInfo

PACIFIC = ZoneInfo("America/Vancouver")

students_bp = Blueprint('students', __name__, url_prefix='/students')

@students_bp.before_request
def before_students_request():
    auth_required('session', 'token')
    if not current_user.has_role('student'):
        abort(403)
    session['current_role'] = 'student'


@students_bp.route('/dashboard')
def student_dashboard():
    session['current_role'] = 'student'
    courses = (
        db.session.query(Course, User)
        .join(User, Course.instructor_id == User.id)
        .join(TARequest, Course.id == TARequest.course_id)
        .filter(
            Course.is_active == True,
            TARequest.is_active == True,
            TARequest.status != 'Filled'
        )
        .all()
    )
    course_data = []
    student_level = current_user.student_year

    for course, instructor in courses:
        match = re.search(r'\d{3}', course.course_code)
        if match:
            course_code_number = int(match.group())
            course_level = course_code_number // 100
        else:
            course_level = 0

        if student_level <= 5:
            is_eligible = student_level > course_level
        elif student_level == 6:
            is_eligible = course_level < 7
        elif student_level == 7:
            is_eligible = True
        else:
            is_eligible = False

        if is_eligible:
            course_data.append({
                'id': course.id,
                'course_code': course.course_code,
                'title': course.title,
                'instructor': f"{instructor.firstname} {instructor.lastname}",
            })

    return render_template('student/student_dashboard.html', courses=course_data)



# @students_bp.route('/apply/<int:course_id>', methods=['POST'])
# def apply_to_course(course_id):
#     student_id = current_user.id
#     course = Course.query.get_or_404(course_id)
#     if not course.is_active:
#         return "This course is no longer accepting applications.", 403

#     # Prevent double‐submits
#     existing = TAApplication.query.filter_by(
#         student_id=student_id,
#         course_id=course_id
#     ).first()
#     if existing:
#         flash("You’ve already applied to this course.", "info")
#         return redirect(url_for('students.candidate_home'))

#     # Load the student's completed profile
#     profile, availability = get_student_profile(student_id)

#     # if not profile:
#     #      flash("Please complete your profile before applying.", "warning")
#     #      return redirect(url_for('students.build_profile'))
#     # if not availability or len(availability) == 0:
#     #      flash("Please set your availability before applying to courses.", "warning")
#     #      return redirect(url_for('students.build_profile'))


#     # Create the application, stamping in all the new fields
#     new_application = TAApplication(
#         student_id      = student_id,
#         course_id       = course_id,
#         status          = ApplicationStatus.Pending,
#         application_date= datetime.utcnow(),

#         # UR4.3: carry over ranked prefs
#         first_pref      = profile.course_pref.get('first'),
#         second_pref     = profile.course_pref.get('second'),
#         third_pref      = profile.course_pref.get('third'),

#         # UR4.3: carry over calendar availability JSON
#         availability    = availability,

#         # UR4.3: carry over key position info
#         position_type   = profile.application_info.get('position_type'),
#         term_applying   = profile.application_info.get('term_applying'),
#         hours_per_week  = profile.application_info.get('hours_per_week'),
#     )

#     db.session.add(new_application)
#     db.session.commit()

#     notify_user(current_user.id, "Application submitted for TA position.", url_for('students.student_dashboard'))


#     after_count = Notification.query.count()
#     # current_app.logger.info(f"Notifications after apply: {after_count}")
    
#     flash("Your application has been submitted!", "success")
#     return redirect(url_for('students.candidate_home'))

@students_bp.route('/apply/<int:course_id>', methods=['POST'])
def apply_to_course(course_id):
    # --- 1) Profile completeness guard ---
    # profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    # if not profile or not profile.is_complete():
    #     flash('Please complete your profile before applying for any course.', 'warning')
    #     return redirect(url_for('students.build_profile'))

    # --- 2) Fetch course and check status ---
    course = Course.query.get_or_404(course_id)
    if not course.is_active:
        return "This course is no longer accepting applications.", 403

    # --- 3) Prevent duplicate applications ---
    existing = TAApplication.query.filter_by(
        student_id=current_user.id,
        course_id=course_id
    ).first()
    if existing:
        flash("You’ve already applied to this course.", "info")
        return redirect(url_for('students.candidate_home'))

    # --- 4) Create and save the new application ---
    new_app = TAApplication(
        student_id       = current_user.id,
        course_id        = course_id,
        status           = ApplicationStatus.Pending,
        application_date = datetime.utcnow(),
    )
    db.session.add(new_app)
    db.session.commit()

    # --- 5) Notify and redirect ---
    notify_user(
        current_user.id,
        "Application submitted for TA position.",
        url_for('students.candidate_home')
    )
    flash("Your application has been submitted!", "success")
    log_action(
        current_user.id,
        datetime.now(PACIFIC),
        ActionType.APPLICATION,
        f"User \"ID{current_user.id}: {current_user.firstname} {current_user.lastname}\" applied for \"{course.course_code} - {course.title}."
    )
    return redirect(url_for('students.candidate_home'))

@students_bp.route('/position/<int:course_id>')
def view_position(course_id):
    student_id = current_user.id
    course = (
        db.session.query(Course, User)
        .join(User, Course.instructor_id == User.id)
        .filter(Course.id == course_id, Course.is_active == True)
        .first()
    )
    if not course:
        return "Course not found", 404

    course_obj, instructor = course
    request_record = TARequest.query.filter_by(course_id=course_id).first()
    request_data = {}

    if request_record:
        response_record = InstructorRequestResponse.query.filter_by(
            request_id=request_record.id
        ).first()

        if response_record:
            details = response_record.r_responses_details or {}
            request_data = {
                "num_requested_tas":       details.get("num_tas"),
                "minimum_grade":           details.get("min_grade"),
                "academic_level":          details.get("academic_level"),
                "ta_experience_preferred": details.get("has_tad_before"),
                "preferred_students":      details.get("preferred_students"),
                "course_taken_within":     details.get("how_recent"),
                "minimum_ta_rating":       details.get("min_rating"),
                "prior_course_taken":      details.get("must_have_taken"),
            }

        request_data["application_deadline"] = request_record.application_deadline

    # Check if student applied
    has_applied = (
        TAApplication.query
        .filter_by(student_id=student_id, course_id=course_id)
        .filter(TAApplication.status == ApplicationStatus.Pending)
        .first()
    )
    application = TAApplication.query.filter_by(
        student_id=student_id, course_id=course_id
    ).first()

    # Fetch all lab assignments for the student and course
    assignment_rows = (
        db.session.query(TAAssignment, LabSchedule)
        .outerjoin(
            LabSchedule,
            (LabSchedule.course_id == TAAssignment.course_id)
            & (LabSchedule.section == TAAssignment.lab_section)
        )
        .filter(TAAssignment.student_id == student_id)
        .filter(TAAssignment.course_id == course_id)
        .all()
    )

    assignments = [
        {
            'assignment_id': a.id,
            'lab_section': a.lab_section,
            'status': a.status.name,
            'lab_day': lab.day_of_week.name if lab else 'N/A',
            'lab_time': f"{lab.start_time.strftime('%H:%M')} - {lab.end_time.strftime('%H:%M')}" if lab else 'N/A'
        }
        for a, lab in assignment_rows
    ]

    has_pending_offer = any(a['status'] == 'Pending' for a in assignments)

    course_data = {
        'id': course_obj.id,
        'course_code': course_obj.course_code,
        'title': course_obj.title,
        'instructor': f"{instructor.firstname} {instructor.lastname}",
        'description': 'We can change this later if we put this in',
        'has_applied': has_applied is not None,
        'assigned_status': 'Pending' if has_pending_offer else None,
        'application_status': application.status.name if application else None,
        'application_id': application.id if application else None,
        'assignments': assignments,
        **request_data
    }

    return render_template(
        'student/view_position.html',
        course=course_data,
        assignments=assignments
    )


@students_bp.route('/home')
def candidate_home():
    student_id = current_user.id
    AssignmentAlias = aliased(TAAssignment)

    pending_applications = (
        db.session.query(TAApplication, Course, User)
        .join(Course, TAApplication.course_id == Course.id)
        .join(User, Course.instructor_id == User.id)
        .outerjoin(
            AssignmentAlias,
            (AssignmentAlias.course_id == Course.id) &
            (AssignmentAlias.student_id == student_id)
        )
        .filter(TAApplication.student_id == student_id)
        .filter(TAApplication.status == ApplicationStatus.Pending)
        .filter(AssignmentAlias.id.is_(None))
        .filter(TAApplication.is_active == True)
        .filter(Course.is_active == True)
        .all()
    )

    application_data = []
    for app, course, instructor in pending_applications:
        application_data.append({
            'id':          app.id,
            'course_id':   course.id,
            'course_code': course.course_code,
            'title':       course.title,
            'instructor':  f"{instructor.firstname} {instructor.lastname}",
            'status':      app.status.name,
            'date':        app.application_date.strftime('%Y-%m-%d')
        })

    active_assignments = (
        db.session.query(TAAssignment, Course, User, LabSchedule)
        .join(Course, TAAssignment.course_id == Course.id)
        .join(User, Course.instructor_id == User.id)
        .outerjoin(
            LabSchedule,
            (LabSchedule.course_id == Course.id) &
            (LabSchedule.section == TAAssignment.lab_section)
        )
        .filter(TAAssignment.student_id == student_id)
        .filter(TAAssignment.status.in_(['Pending', 'Accepted', 'Confirmed']))
        .filter(TAAssignment.is_active == True)
        .filter(Course.is_active == True)
        .all()
    )

    task_data = []
    for assignment, course, instructor, lab in active_assignments:
        lab_day  = lab.day_of_week.name if lab else "N/A"
        lab_time = (
            f"{lab.start_time.strftime('%H:%M')} - "
            f"{lab.end_time.strftime('%H:%M')}"
        ) if lab else "N/A"

        task_data.append({
            'course_id':   course.id,
            'course_code': course.course_code,
            'title':       course.title,
            'lab_section': assignment.lab_section,
            'instructor':  f"{instructor.firstname} {instructor.lastname}",
            'lab_day':     lab_day,
            'lab_time':    lab_time,
            'status':      assignment.status.name
        })

    declined_assignments = (
        db.session.query(TAAssignment, Course, User, LabSchedule)
        .join(Course, TAAssignment.course_id == Course.id)
        .join(User, Course.instructor_id == User.id)
        .outerjoin(
            LabSchedule,
            (LabSchedule.course_id == Course.id) &
            (LabSchedule.section == TAAssignment.lab_section)
        )
        .filter(TAAssignment.student_id == student_id)
        .filter(TAAssignment.status == 'Declined')
        .filter(TAAssignment.is_active == True)
        .filter(Course.is_active == True)
        .all()
    )

    declined_data = []
    for assignment, course, instructor, lab in declined_assignments:
        lab_day  = lab.day_of_week.name if lab else "N/A"
        lab_time = (
            f"{lab.start_time.strftime('%H:%M')} - "
            f"{lab.end_time.strftime('%H:%M')}"
        ) if lab else "N/A"

        declined_data.append({
            'course_id':   course.id,
            'course_code': course.course_code,
            'title':       course.title,
            'lab_section': assignment.lab_section,
            'instructor':  f"{instructor.firstname} {instructor.lastname}",
            'lab_day':     lab_day,
            'lab_time':    lab_time,
            'status':      assignment.status.name
        })

    return render_template(
        'student/candidate_home.html',
        applications=application_data,
        tasks=task_data,
        declined=declined_data
    )


@students_bp.route('/build-profile', methods=['GET', 'POST'])
@login_required
def build_profile():
    """Handle build/edit profile page."""
    if request.method == 'POST':
        try:
            form = request.form.to_dict()
            form['program'] = form.get('program', '').strip()
            form['name'] = form.get('name', '').strip()
            form['student_number'] = form.get('student_number', '').strip()
            transcript = request.files.get('transcript_upload')

            # Save student profile and availability
            save_student_profile(current_user.id, form, transcript)
            availability = json.loads(form.get('availability_data', '{}'))
            save_student_availability(current_user.id, availability)

            session.pop('new_user_signup', None)
            flash("Profile saved successfully!", "success")
            return redirect(url_for('students.candidate_home'))
        except Exception as e:
            # current_app.logger.error(f"Error saving profile: {e}")
            flash("Error saving profile. Please try again.", "danger")
            return redirect(url_for('students.build_profile'))

    # Fetch current student profile
    profile_obj, availability = get_student_profile(current_user.id)
    if profile_obj and profile_obj.exam_details:
        try:
            exam_list = json.loads(profile_obj.exam_details)
        except ValueError:
            exam_list = []
    else:
        exam_list = []

    # 2. build the profile dict (with default position logic)
    if profile_obj:
        year       = profile_obj.year_of_study or ""
        default_pos = (
            "GTA_Masters" if year == "Graduate"
            else "UTA"        if year.isdigit() and int(year) >= 3
            else ""
        )

        
    if profile_obj:
        profile = {
            'name': profile_obj.name or f"{current_user.firstname} {current_user.lastname}",
            'email': current_user.email,
            'student_number': profile_obj.student_number,
            'employee_id': profile_obj.employee_id,
            'year_of_study': profile_obj.year_of_study,
            'program': profile_obj.program,
            'degree': profile_obj.degree,
            'faculty': profile_obj.faculty,
            'first_preference': profile_obj.course_pref.get('first') if profile_obj.course_pref else "",
            'second_preference': profile_obj.course_pref.get('second') if profile_obj.course_pref else "",
            'third_preference': profile_obj.course_pref.get('third') if profile_obj.course_pref else "",
            'previous_ta_experience': profile_obj.ta_experience.get("details", "") if profile_obj.ta_experience else "",
            'skills_qualifications': ", ".join(profile_obj.skill.get("programming", [])) if profile_obj.skill else "",
            'position_type': profile_obj.application_info.get('position_type') or default_pos,
            'term_applying': profile_obj.application_info.get('term_applying') if profile_obj.application_info else "",
            'hours_per_week': profile_obj.application_info.get('hours_per_week') if profile_obj.application_info else "",
            'resides_in_kelowna': profile_obj.application_info.get('resides_in_kelowna') if profile_obj.application_info else "",
            'residence_status': profile_obj.application_info.get('residence_status') if profile_obj.application_info else "",
            'full_time_student': profile_obj.application_info.get('full_time_student') if profile_obj.application_info else "",
            'other_positions': profile_obj.application_info.get('other_positions') if profile_obj.application_info else "",
            'other_positions_description': profile_obj.application_info.get('other_positions_description') if profile_obj.application_info else "",
            'availability_data': "\n".join(
                f"{day}: {', '.join(times if isinstance(times, list) else [str(times)])}"
                for day, times in (profile_obj.availability or {}).items()
            ),
            # <— add this line so the template can JSON-serialize it:
            'availability': profile_obj.availability or {},
            'final_exam_availability': profile_obj.final_exam_avail,      # ← add this
            'exam_period_details':     profile_obj.exam_details,   
            'transcript_filename': profile_obj.transcript_filename,
        }
        is_editing = True
    else:
        profile = {
            # personal & academic (fallbacks can be blank or pull from user)
            'name':                    '',
            'email':                   current_user.email,
            'student_number':          '',
            'employee_id':             '',
            'year_of_study':           '',
            'program':                 '',
            'degree':                  '',
            'faculty':                 '',

            # preferences
            'first_preference':        '',
            'second_preference':       '',
            'third_preference':        '',

            # experience & skills
            'previous_ta_experience':  '',
            'skills_qualifications':   '',

            # position info
            'position_type':           '',
            'term_applying':           '',
            'hours_per_week':          '',

            # status radios
            'resides_in_kelowna':      '',
            'residence_status':        '',
            'full_time_student':       '',

            # other positions
            'other_positions':         '',
            'other_positions_description': '',

            # weekly availability
            'availability':            {},

            # final exam availability
 
            'final_exam_availability': '',
            'exam_period_details':     [],
            # transcript
            'transcript_filename':     '',
        }
    is_editing = False

    # Get distinct terms from the Course table for dropdown
    # terms = db.session.query(Course.term).distinct().order_by(Course.term.desc()).all()
    # terms_list = [t[0] for t in terms if t[0]]
    terms_list = get_all_terms()

    hide_sidebar = False
    return render_template(
        'student/build_profile.html',
        user=current_user,
        profile=profile,
        is_editing=is_editing,
        hide_sidebar=hide_sidebar,
        terms=terms_list
    )


@students_bp.route('/submit-profile', methods=['POST'])
@login_required
def submit_profile():
    """Handle profile submission (POST) for students"""
    form_data = request.form.to_dict(flat=True)

# Strip unwanted spaces
    form_data['program'] = form_data.get('program', '').strip()
    form_data['name'] = form_data.get('name', '').strip()
    form_data['student_number'] = form_data.get('student_number', '').strip()

    files = request.files
    

    user_id = current_user.id

    transcript = request.files.get('transcript_upload')
    availability_json = form_data.get('availability_data', '{}')
    try:
        # 1) Student number is required
        if not form_data['student_number']:
            raise ValueError("Student Number is required")

        # 2) Email must be valid
        email = form_data.get('email', '').strip()
        import re
        if not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
            raise ValueError("Invalid email format")

        # 3) Parse availability JSON
        availability_data = json.loads(availability_json or '{}')

        # 4) Do the save
        profile = save_student_profile(current_user.id, form_data, transcript)
        save_student_availability(current_user.id, availability_data)

        flash('Profile successfully saved!', 'success')
        log_action(
            current_user.id,
            datetime.now(PACIFIC),
            ActionType.PROFILE_UPDATE,
            f"User \"ID{current_user.id}: {current_user.firstname} {current_user.lastname}\" updated the profile."
        )
        return redirect(url_for('students.build_profile'))
    except ValueError as e:
        msg = str(e)
        # re-raise our duplicate-preferences error so pytest.raises() can catch it
        if 'Duplicate course preferences' in msg:
            raise
        # otherwise it's a normal validation error (e.g. missing student number/email)
        flash(msg, 'danger')
        return redirect(url_for('students.build_profile'))
    except Exception:
        flash('Error saving profile. Please try again.', 'danger')
        return redirect(url_for('students.build_profile'))



@students_bp.route('/withdraw/<int:application_id>', methods=['POST'])
def withdraw_application(application_id):
    application = TAApplication.query.get_or_404(application_id)
    assigned = TAAssignment.query.filter_by(
        student_id=application.student_id,
        course_id=application.course_id
    ).first()
    if assigned:
        abort(403)

    sid = application.student_id
    course = Course.query.get(application.course_id)

    db.session.delete(application)
    db.session.commit()

    notify_user(current_user.id, "You withdrew your application.", url_for('students.candidate_home'))

    after = Notification.query.count()
   #current_app.logger.info(f"[DEBUG] Notifications after apply: {after}")
    return redirect(url_for('students.candidate_home'))

@students_bp.route('/withdraw_offer/<int:course_id>', methods=['POST'])
def withdraw_offer(course_id):
    assignment = TAAssignment.query.filter_by(
        student_id=current_user.id, course_id=course_id
    ).first()
    if assignment:
        assignment.status    = 'Withdrawn'
        assignment.is_active = False
        db.session.commit()

        course = Course.query.get(course_id)
        log_action(
            current_user.id,
            datetime.now(PACIFIC),
            ActionType.WITHDRAW,
            f"User \"ID{current_user.id}: {current_user.firstname} {current_user.lastname}\" withdraw the application for \"{course.cource_code} - {course.title}\"."
        )
        notify_user(current_user.id, f"You withdrew your offer/assignment for {course.course_code}.",
                    url_for('students.candidate_home'))
    return redirect(url_for('students.candidate_home'))


@students_bp.route('/accept_offer/<int:course_id>', methods=['POST'])
def accept_offer(course_id):
    assignment = TAAssignment.query.filter_by(
        student_id=current_user.id, course_id=course_id
    ).first()
    if assignment:
        assignment.status = 'Accepted'
        db.session.commit()

        course = Course.query.get(course_id)
        notify_user(current_user.id, f"Offer accepted for {course.course_code}.",
                    url_for('students.candidate_home'))
    return redirect(url_for('students.candidate_home'))


@students_bp.route('/decline_offer/<int:course_id>', methods=['POST'])
def decline_offer(course_id):
    student_id  = current_user.id
    assignment  = TAAssignment.query.filter_by(
        student_id=student_id, course_id=course_id
    ).first()
    application = TAApplication.query.filter_by(
        student_id=student_id, course_id=course_id
    ).first()

    if assignment:
        assignment.status = 'Declined'
    if application:
        application.status = ApplicationStatus.Rejected

    db.session.commit()

    course = Course.query.get(course_id)
    notify_user(student_id, f"You declined the offer for {course.course_code}.",
                url_for('students.candidate_home'))
    return redirect(url_for('students.candidate_home'))


@students_bp.route('/availability', methods=['GET', 'POST'])
def availability():
    user_id = current_user.id
    if request.method == 'POST':
        selected = request.form.getlist('availability')
        StudentAvailability.query.filter_by(user_id=user_id).delete()
        for entry in selected:
            day_str, time_str = entry.split('_')
            start_t = datetime.strptime(time_str, "%H:%M").time()
            end_t   = (datetime.combine(date.today(), start_t) + timedelta(hours=1)).time()

            new_slot = StudentAvailability(
                user_id=user_id,
                day_of_week=day_str.capitalize(),
                start_time=start_t,
                end_time=end_t
            )
            db.session.add(new_slot)
        db.session.commit()

        notify_user(
            user_id,
            "Your availability has been updated.",
            url_for('students.build_profile')
        )
        return redirect(url_for('students.availability'))

    existing = StudentAvailability.query.filter_by(user_id=user_id).all()
    saved_slots = {
        f"{entry.day_of_week.name}_{entry.start_time.strftime('%H:%M')}"
        for entry in existing
    }
    return render_template('student/timetable.html', saved_slots=saved_slots)


@students_bp.route('/name/<string:name>')
def get_student_by_name(name):
    return render_template('student_dashboard.html', name=name)


@students_bp.route('/id/<int:id>')
def get_student_by_id(id):
    return render_template('student_dashboard.html', id=id)


@students_bp.route('/name/<string:name>/id/<int:id>')
def get_student_by_name_and_id(name, id):
    return render_template('student_dashboard.html', name=name, id=id)


@students_bp.route('/')
def index():
    return render_template('student_dashboard.html')# Additional routes for accepting/declining lab-specific offers
  
@students_bp.route('/accept-offer/<int:assignment_id>', methods=['POST'])
@login_required
def accept_lab_offer(assignment_id):
    """Accept a TA lab assignment offer."""
    assignment = TAAssignment.query.get_or_404(assignment_id)
    assignment.status = AssignmentStatus.Accepted
    assigned_lab = LabSchedule.query.filter_by(course_id=assignment.course_id, section=assignment.lab_section).first()

    assigned_slot = StudentSchedule(
        student_id=assignment.student_id,
        day_of_week=assigned_lab.day_of_week.value,
        start_time=assigned_lab.start_time,
        end_time=assigned_lab.end_time
    )
    db.session.add_all([assignment, assigned_slot])
    db.session.commit()

    flash(f"You have accepted the lab offer for course ID {assignment.course_id}.", "success")
    log_action(
        current_user.id,
        datetime.now(PACIFIC),
        ActionType.ACCEPT_OFFER,
        f"User \"ID{current_user.id}: {current_user.firstname} {current_user.lastname}\" accepted the offer for \"{assignment.course.course_code} - {assignment.course.title}\"."
    )
    return redirect(url_for('students.view_position', course_id=assignment.course_id))


@students_bp.route('/decline-offer/<int:assignment_id>', methods=['POST'])
@login_required
def decline_lab_offer(assignment_id):
    """Decline a TA lab assignment offer."""
    assignment = TAAssignment.query.get_or_404(assignment_id)
    assignment.status = AssignmentStatus.Declined
    # Reset optional fields
    if hasattr(assignment, "assigned_day"):
        assignment.assigned_day = None
    if hasattr(assignment, "assigned_hour"):
        assignment.assigned_hour = None
    db.session.commit()

    assigned_lab = LabSchedule.query.filter_by(course_id=assignment.course_id, section=assignment.lab_section).first()

    assigned_slot = StudentSchedule(
        student_id=assignment.student_id,
        day_of_week=assigned_lab.day_of_week.value,
        start_time=assigned_lab.start_time,
        end_time=assigned_lab.end_time
    )
    db.session.add_all([assignment, assigned_slot])
    db.session.commit()

    flash(f"You have declined the lab offer for course ID {assignment.course_id}.", "info")
    log_action(
        current_user.id,
        datetime.now(PACIFIC),
        ActionType.DECLINE,
        f"User \"ID{current_user.id}: {current_user.firstname} {current_user.lastname}\" declined the offer for \"{assignment.course.course_code} - {assignment.course.title}\"."
    )
    return redirect(url_for('students.view_position', course_id=assignment.course_id))
