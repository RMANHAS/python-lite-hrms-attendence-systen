from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from .models import Employee, Attendance
import json
import datetime

# ==============================
# 0️⃣ Admin Login
# ==============================
@csrf_exempt
def admin_login(request):
    if request.method == "POST":
        data = json.loads(request.body)
        user = authenticate(
            username=data.get("username"),
            password=data.get("password")
        )
        if user is not None and user.is_staff:
            login(request, user)
            return JsonResponse({"message": "Login successful"})
        else:
            return JsonResponse({"error": "Invalid credentials"}, status=401)


# ==============================
# 1️⃣ Add Employee
# ==============================

# @csrf_exempt
# def add_employee(request):
#     # Check if admin is logged in
#     if not request.user.is_authenticated:
#         return JsonResponse({"error": "Authentication required"}, status=401)

#     if request.method == "POST":
#         data = json.loads(request.body)
#         if Employee.objects.filter(employee_id=data["employee_id"]).exists():
#             return JsonResponse({"error": "Employee ID already exists"}, status=400)
#         emp = Employee(
#             employee_id=data["employee_id"],
#             full_name=data["full_name"],
#             email=data["email"],
#             department=data["department"]
#         )
#         emp.save()
#         return JsonResponse({"message": "Employee added successfully"})

@csrf_exempt
def add_employee(request):

    if request.method != "POST":
        return JsonResponse({"error": "Only POST method allowed"}, status=405)

    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    try:
        data = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"error": "Invalid JSON format"}, status=400)

    required_fields = ["employee_id", "full_name", "email", "department"]
    for field in required_fields:
        if field not in data:
            return JsonResponse({"error": f"{field} is required"}, status=400)

    # ✅ MongoEngine duplicate check
    if Employee.objects(employee_id=data["employee_id"]).first():
        return JsonResponse({"error": "Employee ID already exists"}, status=400)

    # ✅ MongoEngine create
    emp = Employee(
        employee_id=data["employee_id"],
        full_name=data["full_name"],
        email=data["email"],
        department=data["department"]
    )
    emp.save()

    return JsonResponse({"message": "Employee added successfully"}, status=201)
# ==============================
# 2️⃣ View All Employees
# ==============================
@csrf_exempt
@login_required
def list_employees(request):
    if request.method == "GET":
        employees = Employee.objects()
        data = []
        for emp in employees:
            data.append({
                "employee_id": emp.employee_id,
                "full_name": emp.full_name,
                "email": emp.email,
                "department": emp.department,
            })
        return JsonResponse(data, safe=False)


# ==============================
# 3️⃣ Delete Employee
# ==============================
@csrf_exempt
@login_required
def delete_employee(request, emp_id):
    if request.method == "DELETE":
        emp = Employee.objects(employee_id=emp_id).first()
        if not emp:
            return JsonResponse({"error": "Employee not found"}, status=404)
        emp.delete()
        return JsonResponse({"message": "Employee deleted"})


# ==============================
# 4️⃣ Mark Attendance
# ==============================
@csrf_exempt
@login_required
def mark_attendance(request):
    if request.method == "POST":
        data = json.loads(request.body)
        emp = Employee.objects(employee_id=data["employee_id"]).first()
        if not emp:
            return JsonResponse({"error": "Employee not found"}, status=404)

        # Convert string date to datetime object
        try:
            date_obj = datetime.datetime.strptime(data["date"], "%Y-%m-%d").date()
        except ValueError:
            return JsonResponse({"error": "Invalid date format, use YYYY-MM-DD"}, status=400)

        # Check if attendance for this date already exists
        if Attendance.objects(employee=emp, date=date_obj):
            return JsonResponse({"error": "Attendance already marked for this date"}, status=400)

        attendance = Attendance(
            employee=emp,
            date=date_obj,
            status=data["status"]
        )
        attendance.save()
        return JsonResponse({"message": "Attendance marked"})


# ==============================
# 5️⃣ View Attendance per Employee
# ==============================
# @csrf_exempt
# @login_required
# def view_attendance(request, emp_id):
#     if request.method == "GET":
#         emp = Employee.objects(employee_id=emp_id).first()
#         if not emp:
#             return JsonResponse({"error": "Employee not found"}, status=404)

#         records = Attendance.objects(employee=emp).order_by("date")
#         data = []
#         for record in records:
#             data.append({
#                 "date": str(record.date),
#                 "status": record.status
#             })
#         return JsonResponse(data, safe=False)


@login_required
def view_attendance(request, emp_id):
    if request.method == "GET":
        # Fetch the employee by employee_id
        emp = Employee.objects(employee_id=emp_id).first()
        if not emp:
            return JsonResponse({"error": "Employee not found"}, status=404)

        # Fetch attendance records for this employee, ordered by date
        records = Attendance.objects(employee=emp).order_by("date")
        data = [
            {
                "date": record.date.strftime("%Y-%m-%d"),
                "status": record.status
            }
            for record in records
        ]

        return JsonResponse({"employee_id": emp.employee_id,
                             "full_name": emp.full_name,
                             "attendance": data})