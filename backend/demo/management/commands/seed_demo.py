from datetime import datetime, time, timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from announcements.models import Announcement
from attendance.models import Attendance
from coverup.models import CoverUpShift
from employee_inquiries.models import Inquiry
from employee_leaves.models import LeaveRequest
from notifications.models import Notification
from payroll.models import Department, EmployeeProfile
from roles.models import Role, UserRoleAssignment
from shifts.models import Shift
from swaps.models import SwapShiftRequest

# Every person here is made up. example.com addresses can never belong to anyone.
ADMIN = ("admin@example.com", "Alex Morgan", "DEMO-A1")
EMPLOYEES = [
    # email, name, ID code, role, department, weekly base salary
    ("maya.chen@example.com", "Maya Chen", "DEMO-E1", "Shift Lead", "Warehouse", 960),
    ("liam.ortiz@example.com", "Liam Ortiz", "DEMO-E2", "Picker", "Warehouse", 800),
    ("noor.haddad@example.com", "Noor Haddad", "DEMO-E3", "Forklift Operator", "Warehouse", 920),
    ("sofia.rossi@example.com", "Sofia Rossi", "DEMO-E4", "Customer Service", "Office", 840),
    ("ethan.brooks@example.com", "Ethan Brooks", "DEMO-E5", "Picker", "Warehouse", 800),
    ("amara.okafor@example.com", "Amara Okafor", "DEMO-E6", "Customer Service", "Office", 840),
]
ROLES = {"Shift Lead": 24, "Picker": 20, "Forklift Operator": 23, "Customer Service": 21}
SLOTS = [(time(7), time(15)), (time(13), time(21)), (time(22), time(6))]
LOCATIONS = ["Main Warehouse", "Front Desk", "Loading Dock"]


class Command(BaseCommand):
    help = "Reset the made-up demo data, with dates relative to today."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEMO_MODE:
            raise CommandError("Refusing to run: DEMO_MODE is not True.")

        User = get_user_model()
        if User.objects.exclude(email__endswith="@example.com").exists():
            raise CommandError("Refusing to run: this database contains non-demo users.")

        for model in (SwapShiftRequest, CoverUpShift, Attendance, Shift, Inquiry, LeaveRequest,
                      Notification, Announcement, EmployeeProfile, Department, UserRoleAssignment, Role):
            model.objects.all().delete()

        def person(email, name, code, staff=False):
            user, _ = User.objects.get_or_create(email=email, defaults={"id_code": code})
            user.name, user.id_code, user.is_staff, user.is_active = name, code, staff, True
            user.first_name, user.last_name = name.split(" ", 1)
            user.city, user.state, user.country = "Toronto", "Ontario", "Canada"
            user.set_unusable_password()  # only reachable through the demo login
            user.save()
            return user

        person(*ADMIN, staff=True)
        roles = {name: Role.objects.create(name=name, pay_per_hour=pay) for name, pay in ROLES.items()}
        staff = []
        for email, name, code, role, department, salary in EMPLOYEES:
            user = person(email, name, code)
            UserRoleAssignment.objects.create(user=user, role=roles[role])
            EmployeeProfile.objects.create(
                user=user,
                department=Department.objects.get_or_create(name=department)[0],
                base_salary=salary,
            )
            staff.append(user)

        today = timezone.localdate()
        now = timezone.now()
        shifts = {}
        for day in range(-7, 11):
            for index, user in enumerate(staff):
                if (day + index) % 3 == 0:
                    continue  # day off
                start, end = SLOTS[index % 3]
                status = "confirmed" if day < 3 else ("pending" if (day + index) % 2 else "employee_confirmed")
                date = today + timedelta(days=day)
                shift = Shift.objects.create(
                    employee=user, date=date, start_time=start, end_time=end,
                    location=LOCATIONS[index % 3], status=status,
                )
                shifts.setdefault(user.id, []).append(shift)
                if day < 0:
                    began = timezone.make_aware(datetime.combine(date, start))
                    Attendance.objects.create(
                        shift=shift, employee=user,
                        clock_in_time=began + timedelta(minutes=index),
                        clock_out_time=began + timedelta(hours=8),
                        clock_in_location=LOCATIONS[index % 3], clock_out_location=LOCATIONS[index % 3],
                    )

        def upcoming(user):
            return [shift for shift in shifts[user.id] if shift.date > today]

        maya, liam, noor, sofia, ethan, amara = staff
        for user, subject, message, answer, hours in [
            (maya, "Parking pass", "Where do I pick up my new parking pass?", None, 3),
            (sofia, "Uniform size", "Could I exchange my uniform for a larger size?",
             "Yes, please stop by the office this week.", 28),
            (ethan, "Training dates", "When is the next forklift training session?", None, 50),
        ]:
            item = Inquiry.objects.create(employee=user, subject=subject, message=message, answer=answer)
            Inquiry.objects.filter(pk=item.pk).update(created_at=now - timedelta(hours=hours))

        for user, days, slot, reason, status, hours in [
            (liam, 6, "afternoon", "Family event", "pending", 8),
            (maya, 9, "morning", "Medical appointment", "approved", 30),
            (noor, 5, "night", "Moving house", "pending", 55),
        ]:
            item = LeaveRequest.objects.create(
                employee=user, shift_date=today + timedelta(days=days), shift_time=slot,
                location="Main Warehouse", reason=reason, status=status,
            )
            LeaveRequest.objects.filter(pk=item.pk).update(created_at=now - timedelta(hours=hours))

        SwapShiftRequest.objects.create(
            requested_by=maya, give_up_shift=upcoming(maya)[0], desired_shift=upcoming(liam)[0])
        SwapShiftRequest.objects.create(
            requested_by=amara, give_up_shift=upcoming(amara)[0], desired_shift=upcoming(sofia)[0], status="approved")
        CoverUpShift.objects.create(shift=upcoming(ethan)[1], posted_by=ethan)
        CoverUpShift.objects.create(shift=upcoming(noor)[1], posted_by=noor, claimed_by=liam, status="claimed")

        for topic, message in [
            ("Safety meeting", "Please join the monthly safety meeting on Friday at 2 PM in the break room."),
            ("Holiday schedule", "The holiday schedule is ready. Check your shifts and confirm them."),
        ]:
            Announcement.objects.create(topic=topic, message=message).recipients.set(staff)

        Notification.objects.create(recipient=maya, notification_type="leave", message="Your leave request was approved.")
        Notification.objects.create(
            recipient=maya, notification_type="shift",
            message=f"You have a new shift on {upcoming(maya)[0].date}.")

        self.stdout.write(self.style.SUCCESS(f"Demo data ready: {Shift.objects.count()} shifts, {len(staff)} employees."))
