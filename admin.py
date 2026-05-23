from django.contrib import admin
from django.core.mail import send_mail
from .models import Student, Result


class StudentAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'status')
    list_filter = ('status',)
    actions = ['approve_students']

    def approve_students(self, request, queryset):
        for student in queryset:
            student.status = 'approved'
            student.save()

            send_mail(
                'Account Approved',
                f'Hello {student.name}, your account is approved. You can login now.',
                'your_email@gmail.com',
                [student.email],
                fail_silently=False,
            )


class ResultAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'marks')


admin.site.register(Student, StudentAdmin)
admin.site.register(Result, ResultAdmin)