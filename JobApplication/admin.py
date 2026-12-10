from django.contrib import admin
from .models import Customer,Job, SavedJob,AppliedJob,Admin

# Register your models here.
admin.site.register(Customer)
admin.site.register(Job)
admin.site.register(SavedJob)
admin.site.register(Admin)

@admin.register(AppliedJob)
class AppliedJobAdmin(admin.ModelAdmin):
    list_display = ('id','full_name','email','mobile','job','qualification','status','applied_at')
    list_filter = ('status','applied_at')
    search_fields = ('full_name','email','mobile','customer__username','job__job_title')
    list_editable = ('status',)
    readonly_fields = ('applied_at',)
    ordering = ('-applied_at',)