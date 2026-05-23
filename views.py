from django.shortcuts import render, redirect
from .models import Student, Result

# 🔢 Grade logic
def calculate_grade(marks):
    if marks >= 90:
        return 'A'
    elif marks >= 75:
        return 'B'
    elif marks >= 50:
        return 'C'
    else:
        return 'F'


def login_view(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        student = Student.objects.filter(email=email, password=password).first()

        if student:
            if student.status != 'approved':
                return render(request, 'login.html', {'error': 'Wait for admin approval'})
            
            request.session['student_id'] = student.id
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid login'})

    return render(request, 'login.html')

# 📝 REGISTER
def register(request):
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phone = request.POST.get('phone')

        if Student.objects.filter(email=email).exists():
            return render(request, 'register.html', {
                'error': 'Email already exists'
            })

        Student.objects.create(
            name=name,
            email=email,
            password=password,
            phone=phone,
            status='pending'
        )

        return render(request, 'login.html', {
            'msg': 'Registered successfully! Wait for approval.'
        })

    return render(request, 'register.html')
# 📊 DASHBOARD
def dashboard(request):
    student_id = request.session.get('student_id')

    if not student_id:
        return redirect('login')

    student = Student.objects.get(id=student_id)
    results = Result.objects.filter(student=student)

    total = sum(r.marks for r in results)
    count = results.count()
    percentage = total / count if count else 0

    for r in results:
        r.grade = calculate_grade(r.marks)

    overall_grade = calculate_grade(percentage)

    return render(request, 'dashboard.html', {
        'student': student,
        'results': results,
        'percentage': round(percentage, 2),
        'overall_grade': overall_grade
    })


# 🚪 LOGOUT
def logout_view(request):
    request.session.flush()
    return redirect('login')


# 🔐 CHANGE PASSWORD
def change_password(request):
    student_id = request.session.get('student_id')

    if not student_id:
        return redirect('login')

    student = Student.objects.get(id=student_id)

    if request.method == "POST":
        old = request.POST.get('old_password')
        new = request.POST.get('new_password')

        if student.password == old:
            student.password = new
            student.save()
            return render(request, 'change_password.html', {'msg': 'Updated successfully'})
        else:
            return render(request, 'change_password.html', {'error': 'Wrong password'})

    return render(request, 'change_password.html')