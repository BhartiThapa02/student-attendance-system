from django.contrib import admin
from django.utils import timezone
from django.utils.html import format_html
from .models import Student, Attendance


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['roll_number', 'name', 'grade', 'section', 'created_at']
    list_filter = ['grade', 'section']
    search_fields = ['roll_number', 'name']
    list_per_page = 20


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'date', 'formatted_check_in_time', 'formatted_check_out_time', 'status']
    list_filter = ['date', 'status', 'student__grade']
    search_fields = ['student__roll_number', 'student__name']
    date_hierarchy = 'date'
    list_per_page = 30
    
    def formatted_check_in_time(self, obj):
        if obj.check_in_time:
            # Convert to local timezone and format as 12-hour with AM/PM
            local_time = timezone.localtime(obj.check_in_time)
            return local_time.strftime('%I:%M %p')
        return "-"
    formatted_check_in_time.short_description = 'Check In Time'
    formatted_check_in_time.admin_order_field = 'check_in_time'
    
    def formatted_check_out_time(self, obj):
        if obj.check_out_time:
            # Convert to local timezone and format as 12-hour with AM/PM
            local_time = timezone.localtime(obj.check_out_time)
            return local_time.strftime('%I:%M %p')
        return "-"
    formatted_check_out_time.short_description = 'Check Out Time'
    formatted_check_out_time.admin_order_field = 'check_out_time'

