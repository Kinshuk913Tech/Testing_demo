from datetime import date, timedelta

from django.db import transaction

from app.models import (
    Attendance,
    Attendance_Report,
    Course,
    CustomUser,
    Session_Year,
    Staff,
    Student,
    StudentResult,
    Subject,
)

GUEST_EMAIL = 'guest@erp.com'
GUEST_PASSWORD = 'guest123'
GUEST_USER_TYPE = '1'


def _unique_username(base_username):
    username = base_username
    counter = 1
    while CustomUser.objects.filter(username=username).exists():
        username = f'{base_username}_{counter}'
        counter += 1
    return username


def ensure_guest_user():
    if CustomUser.objects.filter(email=GUEST_EMAIL).exists():
        return
    CustomUser.objects.create_user(
        username=_unique_username('guest'),
        email=GUEST_EMAIL,
        password=GUEST_PASSWORD,
        first_name='Guest',
        last_name='User',
        user_type=GUEST_USER_TYPE,
        is_staff=False,
        is_superuser=False,
    )


def ensure_sample_data():
    if (
        Course.objects.exists()
        or Session_Year.objects.exists()
        or Staff.objects.exists()
        or Student.objects.exists()
        or Subject.objects.exists()
    ):
        return

    with transaction.atomic():
        session_prev = Session_Year.objects.create(
            session_start='2025-07-01',
            session_end='2026-06-30',
        )
        session_curr = Session_Year.objects.create(
            session_start='2026-07-01',
            session_end='2027-06-30',
        )

        cs_course = Course.objects.create(name='B.Tech Computer Science')
        ds_course = Course.objects.create(name='B.Sc Data Science')
        bba_course = Course.objects.create(name='BBA')

        staff_specs = [
            ('demo_staff_1', 'staff1.demo@erp.com', 'Aarav', 'Sharma', 'Male', 'Pune, MH'),
            ('demo_staff_2', 'staff2.demo@erp.com', 'Priya', 'Patel', 'Female', 'Ahmedabad, GJ'),
            ('demo_staff_3', 'staff3.demo@erp.com', 'Rohan', 'Verma', 'Male', 'Bengaluru, KA'),
        ]
        staff_objs = []
        for base_user, email, first, last, gender, address in staff_specs:
            user = CustomUser.objects.filter(email=email).first()
            if user is None:
                user = CustomUser.objects.create_user(
                    username=_unique_username(base_user),
                    email=email,
                    password=None,
                    first_name=first,
                    last_name=last,
                    user_type='2',
                    is_staff=False,
                    is_superuser=False,
                )
            staff_objs.append(
                Staff.objects.create(admin=user, gender=gender, address=address)
            )

        subjects = [
            Subject.objects.create(name='Data Structures', course=cs_course, staff=staff_objs[0]),
            Subject.objects.create(name='Database Systems', course=cs_course, staff=staff_objs[0]),
            Subject.objects.create(name='Machine Learning', course=ds_course, staff=staff_objs[1]),
            Subject.objects.create(name='Business Analytics', course=ds_course, staff=staff_objs[1]),
            Subject.objects.create(name='Financial Accounting', course=bba_course, staff=staff_objs[2]),
        ]

        student_specs = [
            ('demo_student_1', 'student1.demo@erp.com', 'Arjun', 'Mehta', 'Male', 'Mumbai, MH', cs_course, session_curr),
            ('demo_student_2', 'student2.demo@erp.com', 'Ananya', 'Iyer', 'Female', 'Chennai, TN', cs_course, session_curr),
            ('demo_student_3', 'student3.demo@erp.com', 'Kabir', 'Singh', 'Male', 'Delhi, DL', ds_course, session_curr),
            ('demo_student_4', 'student4.demo@erp.com', 'Sneha', 'Nair', 'Female', 'Kochi, KL', ds_course, session_curr),
            ('demo_student_5', 'student5.demo@erp.com', 'Vikram', 'Joshi', 'Male', 'Jaipur, RJ', bba_course, session_prev),
            ('demo_student_6', 'student6.demo@erp.com', 'Dev', 'Kulkarni', 'Male', 'Nagpur, MH', cs_course, session_prev),
        ]
        students = []
        for base_user, email, first, last, gender, address, course, session in student_specs:
            user = CustomUser.objects.filter(email=email).first()
            if user is None:
                user = CustomUser.objects.create_user(
                    username=_unique_username(base_user),
                    email=email,
                    password=None,
                    first_name=first,
                    last_name=last,
                    user_type='3',
                    is_staff=False,
                    is_superuser=False,
                )
            students.append(
                Student.objects.create(
                    admin=user,
                    gender=gender,
                    address=address,
                    course_id=course,
                    session_year_id=session,
                )
            )

        today = date.today()
        att_cs = Attendance.objects.create(
            subject_id=subjects[0],
            attendance_date=today - timedelta(days=1),
            session_year_id=session_curr,
        )
        att_ds = Attendance.objects.create(
            subject_id=subjects[2],
            attendance_date=today - timedelta(days=1),
            session_year_id=session_curr,
        )
        for student in students[:2]:
            Attendance_Report.objects.create(student_id=student, attendance_id=att_cs)
            StudentResult.objects.create(
                student_id=student,
                subject_id=subjects[0],
                assignment_mark=18,
                exam_mark=76,
            )
        for student in students[2:4]:
            Attendance_Report.objects.create(student_id=student, attendance_id=att_ds)
            StudentResult.objects.create(
                student_id=student,
                subject_id=subjects[2],
                assignment_mark=17,
                exam_mark=72,
            )
