from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render

from students.forms import StudentForm
from students.models import Student


def student_list(request):
    search_query = request.GET.get('q', '').strip()
    students = Student.objects.all()

    if search_query:
        students = students.filter(
            Q(student_name__icontains=search_query)
            | Q(roll_number__icontains=search_query)
        )

    return render(
        request,
        'students/student_list.html',
        {
            'students': students,
            'search_query': search_query,
            'total_students': Student.objects.count(),
        },
    )


def add_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student added successfully.')
            return redirect('students:student_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentForm()

    return render(
        request,
        'students/student_form.html',
        {'form': form, 'student': None},
    )


def edit_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)

    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully.')
            return redirect('students:student_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentForm(instance=student)

    return render(
        request,
        'students/student_form.html',
        {'form': form, 'student': student},
    )


def delete_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)

    if request.method == 'POST':
        student.delete()
        messages.success(request, 'Student deleted successfully.')
        return redirect('students:student_list')
    if request.method == 'GET':
        return render(
            request,
            'students/student_confirm_delete.html',
            {'student': student},
        )
    return HttpResponseNotAllowed(['GET', 'POST'])
