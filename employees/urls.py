from django.urls import path
from .views import *

urlpatterns = [
    path("login/", admin_login),                             # Admin login
    path("employees/add/", add_employee),                   # Add Employee
    path("employees/", list_employees),                     # List Employees
    path("employees/delete/<str:emp_id>/", delete_employee),# Delete Employee
    path("attendance/mark/", mark_attendance),             # Mark Attendance
    path("attendance/<str:emp_id>/", view_attendance),     # View Attendance
]