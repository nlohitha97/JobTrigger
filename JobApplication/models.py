from django.db import models
# Create your models here.
class Customer(models.Model):
    username = models.CharField(max_length=100)
    password = models.CharField(max_length=128)
    email = models.CharField(max_length=50)
    mobile = models.CharField(max_length=10)
    address = models.CharField(max_length=100)
    

    def __str__(self):
        return self.username

class Admin(models.Model):
    customer = models.OneToOneField(Customer, on_delete=models.CASCADE)
    is_approved = models.BooleanField(default=False)
    
    
    
class Job(models.Model):
    CATEGORIES = [
        ('FULL-TIME', 'full-time'),
        ('PART-TIME', 'part-time'),
        ('INTERNSHIP', 'internship'),
        ('CONTRACT', 'contract'),
    ]
    STATUS = [
        ('ACTIVE', 'active'),
        ('INACTIVE', 'inactive'),
    ]
    job_title = models.CharField(max_length=100)
    company_name = models.CharField(max_length=50)
    job_role = models.CharField(max_length=100)
    employement_type = models.CharField(max_length=20,choices=CATEGORIES,default='FULL-TIME')
    experienced_required = models.CharField(max_length=100)
    job_location = models.CharField(max_length=100)
    salary = models.CharField(max_length=100)
    no_of_openings = models.IntegerField()
    application_deadline = models.DateField()
    job_status = models.CharField(max_length=20,choices=STATUS,default='ACTIVE')
    required_skills = models.CharField(max_length=100)
    apply_link = models.URLField(max_length=500, blank=True)
    company_logo = models.URLField(max_length=500, blank=True)
    job_description = models.TextField()
    customer = models.ForeignKey(Customer,on_delete=models.CASCADE,null=True,blank=True)
    
    def __str__(self):
        return self.job_title
    
class SavedJob(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE,related_name='saved_jobs')
    job=models.ForeignKey(Job, on_delete=models.CASCADE,related_name='saved_by_customers')
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('customer', 'job') #Ensure a customer can save a job only once
        
    def __str__(self):
        return f"{self.customer.username} saved {self.job.job_title}"
    
# models.py

class AppliedJob(models.Model):
    APPLICATION_STATUS = [
        ('APPLIED', 'Applied'),
        ('UNDER REVIEW', 'Under Review'),
        ('SHORTLISTED', 'Shortlisted'),
        ('REJECTED', 'Rejected'),
        ('SELECTED', 'Selected'),
    ]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='applied_jobs'
    )

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='applied_by_customers'
    )

    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    mobile = models.CharField(max_length=15)
    qualification = models.CharField(max_length=100)
    experience = models.CharField(max_length=100, blank=True)
    cover_letter = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=APPLICATION_STATUS,
        default='APPLIED'
    )

    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('customer', 'job')

    def __str__(self):
        return f"{self.full_name} - {self.job.job_title}"