import random
from datetime import date

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from academics.models import (
    ClassRoom,
    GradeBoundary,
    GradeRemark,
    Session,
    Student,
    Subject,
    TeacherAssignment,
    Term,
)
from core.models import SchoolProfile
from results.models import Comments, PublishRecord, ResultMeta, Score, TraitCategory, TraitItem, TraitRating


class Command(BaseCommand):
    help = "Seed demo Islamiyya school data"

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()

        school, _ = SchoolProfile.objects.get_or_create(
            id=1,
            defaults={
                "name": "EL-MIKO INTERNATIONAL ACADEMY",
                "address": "No. 4 Sabo Layi off Lami Maku GRA Area, Zaria, Kaduna State",
                "phone": "0914-523-478",
                "motto": "SERVICE TO HUMANITY THROUGH EDUCATION",
                "section_name": "ISLAMIYYA SECTION",
                "bank_name": "Ecobank",
                "account_no": "3443060377",
                "account_name": "Karaddeen Uman Miko",
                "school_fees": "0.0%",
            },
        )
        school.name = school.name or "EL-MIKO INTERNATIONAL ACADEMY"
        school.address = school.address or "No. 4 Sabo Layi off Lami Maku GRA Area, Zaria, Kaduna State"
        school.phone = school.phone or "0914-523-478"
        school.motto = school.motto or "SERVICE TO HUMANITY THROUGH EDUCATION"
        school.section_name = school.section_name or "ISLAMIYYA SECTION"
        school.bank_name = school.bank_name or "Ecobank"
        school.account_no = school.account_no or "3443060377"
        school.account_name = school.account_name or "Karaddeen Uman Miko"
        school.school_fees = school.school_fees or "0.0%"
        school.save()

        admin_user, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "role": "school_admin",
                "is_staff": True,
                "is_superuser": True,
                "first_name": "School",
                "last_name": "Admin",
            },
        )
        if created:
            admin_user.set_password("admin12345")
            admin_user.save()

        teacher_user, created = User.objects.get_or_create(
            username="teacher1",
            defaults={
                "role": "teacher",
                "first_name": "Ustaz",
                "last_name": "Idris",
                "is_staff": False,
                "is_superuser": False,
            },
        )
        if created:
            teacher_user.set_password("teacher12345")
            teacher_user.save()

        session_2024, _ = Session.objects.get_or_create(name="2024/2025", defaults={"is_current": False})
        session_2025, _ = Session.objects.get_or_create(name="2025/2026", defaults={"is_current": True})
        session_2025.is_current = True
        session_2025.save()

        term_first, _ = Term.objects.get_or_create(name="First", defaults={"order": 1, "is_current": True})
        term_second, _ = Term.objects.get_or_create(name="Second", defaults={"order": 2, "is_current": False})
        term_third, _ = Term.objects.get_or_create(name="Third", defaults={"order": 3, "is_current": False})
        term_first.is_current = True
        term_first.save()

        class_nur1a, _ = ClassRoom.objects.get_or_create(name="Nur 1", arm="A")
        class_nur1b, _ = ClassRoom.objects.get_or_create(name="Nur 1", arm="B")
        class_ibtidai2b, _ = ClassRoom.objects.get_or_create(name="Ibtida’i 2", arm="B")

        subject_data = [
            ("Qur'an", "القرآن الكريم"),
            ("Hadith", "الحديث"),
            ("Fiqh", "الفقه"),
            ("Tajweed", "التجويد"),
            ("Akhlaq", "الأخلاق"),
            ("Arabic", "اللغة العربية"),
        ]
        subjects = []
        for name, ar in subject_data:
            subject, _ = Subject.objects.get_or_create(name=name, defaults={"subject_ar": ar})
            if not subject.subject_ar:
                subject.subject_ar = ar
                subject.save(update_fields=["subject_ar"])
            subjects.append(subject)

        boundary_data = [
            (70, 100, "A"),
            (60, 69, "B"),
            (50, 59, "C"),
            (45, 49, "D"),
            (40, 44, "E"),
            (0, 39, "F"),
        ]
        for min_score, max_score, grade in boundary_data:
            GradeBoundary.objects.get_or_create(
                min_score=min_score,
                max_score=max_score,
                defaults={"grade_letter": grade},
            )

        remarks = {
            "A": "Excellent",
            "B": "Very Good",
            "C": "Good",
            "D": "Fair",
            "E": "Pass",
            "F": "Fail",
        }
        for grade, remark in remarks.items():
            GradeRemark.objects.get_or_create(grade_letter=grade, defaults={"remark": remark})

        students_payload = [
            ("ADM001", "Muhammad", "Sani", class_nur1a, "M", date(2012, 3, 12)),
            ("ADM002", "Aisha", "Bello", class_nur1a, "F", date(2013, 1, 5)),
            ("ADM003", "Yusuf", "Abdullahi", class_nur1a, "M", date(2011, 9, 22)),
            ("ADM004", "Maryam", "Usman", class_nur1a, "F", date(2012, 5, 8)),
            ("ADM005", "Ibrahim", "Aliyu", class_nur1a, "M", date(2012, 7, 14)),
            ("ADM006", "Khadija", "Musa", class_nur1a, "F", date(2013, 2, 17)),
            ("ADM007", "Abubakar", "Lawal", class_nur1b, "M", date(2012, 6, 9)),
            ("ADM008", "Fatima", "Danjuma", class_nur1b, "F", date(2013, 4, 1)),
            ("ADM009", "Hamza", "Kabir", class_ibtidai2b, "M", date(2011, 11, 3)),
            ("ADM010", "Safiyya", "Nuhu", class_ibtidai2b, "F", date(2011, 10, 12)),
        ]
        students = []
        for adm, first, last, classroom, gender, dob in students_payload:
            student, _ = Student.objects.update_or_create(
                admission_no=adm,
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "class_room": classroom,
                    "gender": gender,
                    "date_of_birth": dob,
                },
            )
            students.append(student)

        attitude_cat, _ = TraitCategory.objects.get_or_create(name=TraitCategory.ATTITUDE)
        performance_cat, _ = TraitCategory.objects.get_or_create(name=TraitCategory.PERFORMANCE)

        attitude_items_data = [
            ("Attitude to School Work", "الاهتمام بالأعمال المدرسية"),
            ("Cooperation with Others", "التعاون مع الآخرين"),
            ("Neatness", "النظافة"),
            ("Punctuality", "الحضور"),
        ]
        performance_items_data = [
            ("Creativity", "الإبداع"),
            ("Fluency", "الطلاقة"),
            ("Handwriting", "الخط"),
            ("Home Work", "الواجبات"),
        ]

        attitude_items = []
        for label_en, label_ar in attitude_items_data:
            item, _ = TraitItem.objects.get_or_create(
                category=attitude_cat,
                label_en=label_en,
                defaults={"label_ar": label_ar},
            )
            attitude_items.append(item)

        performance_items = []
        for label_en, label_ar in performance_items_data:
            item, _ = TraitItem.objects.get_or_create(
                category=performance_cat,
                label_en=label_en,
                defaults={"label_ar": label_ar},
            )
            performance_items.append(item)

        for subject in subjects:
            TeacherAssignment.objects.get_or_create(
                teacher=teacher_user,
                class_room=class_nur1a,
                subject=subject,
                session=session_2025,
                term=term_first,
            )

        # Seed scores and result metadata for Nur 1 A first term.
        target_students = Student.objects.filter(class_room=class_nur1a)
        for student in target_students:
            ResultMeta.objects.get_or_create(
                student=student,
                session=session_2025,
                term=term_first,
                defaults={
                    "exam_no": f"EX-{student.admission_no}",
                    "next_term_begins": date(2026, 1, 12),
                },
            )
            Comments.objects.get_or_create(
                student=student,
                session=session_2025,
                term=term_first,
                defaults={
                    "form_master_comment": "Consistent effort and improved recitation.",
                    "form_master_name": "Ustaz Idris",
                    "headmaster_comment": "Keep up the discipline and focus.",
                    "headmaster_name": "Headmaster Musa",
                    "end_year_remarks": "Promoted in shaa Allah.",
                },
            )

            for item in attitude_items + performance_items:
                TraitRating.objects.update_or_create(
                    student=student,
                    session=session_2025,
                    term=term_first,
                    item=item,
                    defaults={"rating": random.randint(3, 5)},
                )

            for subject in subjects:
                ca1 = random.randint(12, 20)
                ca2 = random.randint(10, 20)
                exam = random.randint(30, 60)
                Score.objects.update_or_create(
                    student=student,
                    subject=subject,
                    session=session_2025,
                    term=term_first,
                    defaults={"ca1": ca1, "ca2": ca2, "exam": exam, "status": Score.STATUS_DRAFT},
                )

        publish_record, _ = PublishRecord.objects.get_or_create(
            class_room=class_nur1a,
            session=session_2025,
            term=term_first,
            defaults={"published_by": admin_user},
        )
        Score.objects.filter(
            student__class_room=class_nur1a,
            session=session_2025,
            term=term_first,
        ).update(status=Score.STATUS_LOCKED)

        self.stdout.write(self.style.SUCCESS("Demo school data seeded successfully."))
        self.stdout.write(f"School: {school.name}")
        self.stdout.write("Admin login: admin / admin12345")
        self.stdout.write("Teacher login: teacher1 / teacher12345")
        self.stdout.write(
            f"Published record: {publish_record.class_room} - {publish_record.session} - {publish_record.term}"
        )
