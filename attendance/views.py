from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q, Count, Sum
from django.utils import timezone
from datetime import date, timedelta
from .models import Student, Attendance


def dashboard(request):
    today = timezone.now().date()
    
    # Statistics
    total_students = Student.objects.count()
    today_check_ins = Attendance.objects.filter(date=today, check_out_time__isnull=True, status='present').count()
    today_check_outs = Attendance.objects.filter(date=today, check_out_time__isnull=False, status='present').count()
    present_today = Attendance.objects.filter(date=today, status='present').count()
    absent_today = total_students - present_today
    
    # Recent activity - only show present students
    recent_activities = Attendance.objects.filter(
        status='present'
    ).select_related('student').order_by('-check_in_time')[:10]
    
    # Currently present students - only those with status='present'
    currently_present = Attendance.objects.filter(
        date=today,
        check_out_time__isnull=True,
        status='present'
    ).select_related('student')
    
    context = {
        'total_students': total_students,
        'today_check_ins': today_check_ins,
        'today_check_outs': today_check_outs,
        'present_today': present_today,
        'absent_today': absent_today,
        'recent_activities': recent_activities,
        'currently_present': currently_present,
    }
    
    return render(request, 'attendance/dashboard.html', context)


def student_list(request):
    students = Student.objects.all()
    search_query = request.GET.get('search', '')
    grade_filter = request.GET.get('grade', '')
    section_filter = request.GET.get('section', '')
    
    if search_query:
        students = students.filter(
            Q(roll_number__icontains=search_query) |
            Q(name__icontains=search_query)
        )
    
    if grade_filter:
        students = students.filter(grade=grade_filter)
    
    if section_filter:
        students = students.filter(section=section_filter)
    
    context = {
        'students': students,
        'search_query': search_query,
        'grade_filter': grade_filter,
        'section_filter': section_filter,
    }
    
    return render(request, 'attendance/student_list.html', context)


def check_in_out(request):
    if request.method == 'POST':
        roll_number = request.POST.get('roll_number', '').strip()
        
        if not roll_number:
            messages.error(request, 'Please enter a roll number.')
            return redirect('check_in_out')
        
        try:
            student = Student.objects.get(roll_number=roll_number)
            today = timezone.now().date()
            now = timezone.now()
            
            # Check if student has already checked in today
            attendance, created = Attendance.objects.get_or_create(
                student=student,
                date=today,
                defaults={
                    'check_in_time': now,
                    'status': 'present'
                }
            )
            
            if not created:
                # Student already checked in, now checking out
                if attendance.check_out_time is None:
                    # If check-in was after 12pm, set check-out to 7pm
                    check_in_local = timezone.localtime(attendance.check_in_time)
                    check_in_hour = check_in_local.hour
                    if check_in_hour >= 12:  # After 12pm (noon)
                        # Set check-out time to 7pm (19:00) on the same date
                        from datetime import datetime, time as dt_time
                        checkout_datetime = timezone.make_aware(
                            datetime.combine(today, dt_time(19, 0))
                        )
                        attendance.check_out_time = checkout_datetime
                    else:
                        attendance.check_out_time = now
                    attendance.save()
                    messages.success(request, f'{student.name} checked out successfully!')
                else:
                    messages.info(request, f'{student.name} has already checked out today.')
            else:
                messages.success(request, f'{student.name} checked in successfully!')
                
        except Student.DoesNotExist:
            messages.error(request, f'Student with roll number {roll_number} not found.')
        
        return redirect('check_in_out')
    
    return render(request, 'attendance/check_in_out.html')


def reports(request):
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    grade_filter = request.GET.get('grade', '')
    
    # Set default dates if not provided
    if not start_date:
        start_date = (timezone.now().date() - timedelta(days=30)).isoformat()
    if not end_date:
        end_date = timezone.now().date().isoformat()
    
    # Get all attendances
    attendances = Attendance.objects.select_related('student').all()
    
    # Filter by date range
    attendances = attendances.filter(date__gte=start_date, date__lte=end_date)
    
    # Filter by grade if provided
    if grade_filter:
        attendances = attendances.filter(student__grade=grade_filter)
    
    # Order by date descending, then by check-in time
    attendances = attendances.order_by('-date', '-check_in_time')
    
    # Group by date
    attendance_by_date = {}
    for attendance in attendances:
        date_key = attendance.date.isoformat()
        if date_key not in attendance_by_date:
            attendance_by_date[date_key] = []
        attendance_by_date[date_key].append(attendance)
    
    context = {
        'attendances': attendances,
        'attendance_by_date': attendance_by_date,
        'start_date': start_date,
        'end_date': end_date,
        'grade_filter': grade_filter,
    }
    
    return render(request, 'attendance/reports.html', context)

