from mongoengine import *
import datetime

connect(
    db="hrms_lite_db",
    host="mongodb://localhost:27017/"
)

# ==========================
# Employee Model
# ==========================

class Employee(Document):
    employee_id = StringField(required=True, unique=True)
    full_name = StringField(required=True)
    email = EmailField(required=True)
    department = StringField(required=True)

    def __str__(self):
        return self.full_name


# ==========================
# Attendance Model
# ==========================

class Attendance(Document):
    employee = ReferenceField(Employee, required=True)
    date = DateField(default=datetime.date.today)
    status = StringField(choices=["Present", "Absent"], required=True)

    def __str__(self):
        return f"{self.employee.full_name} - {self.date}"