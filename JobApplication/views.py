from functools import wraps
from django.contrib.auth.hashers import check_password, make_password
from django.shortcuts import render,redirect,get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.http import HttpResponse, HttpResponseForbidden
from .models import Admin,Customer,Job,SavedJob,AppliedJob
from django.utils import timezone
from django.db.models import Q


def admin_required(view_func):
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        username = request.session.get('username')
        if not username:
            return redirect('open_signin')
        if not Admin.objects.filter(
            customer__username=username,
            is_approved=True,
        ).exists():
            return HttpResponseForbidden('Approved administrator access required.')
        return view_func(request, *args, **kwargs)

    return wrapped_view


# Create your views here.
def index(request):
    return render(request,'index.html')

def open_signup(request):
    return render(request,"signup.html")

def signup(request):
    if request.method == 'POST':
        username = request.POST.get('name')
        password = request.POST.get('password')
        email = request.POST.get('email_field')
        mobile = request.POST.get('phone')
        address = request.POST.get('address')
        if not all([username, password, email, mobile, address]):
            messages.error(request, 'Please complete every field to create your account.')
            return redirect('open_signup')
        if Customer.objects.filter(username__iexact=username).exists():
            messages.error(request, 'That username is already registered.')
            return redirect('open_signup')

        Customer.objects.create(
            username=username,
            password=make_password(password),
            email=email,
            mobile=mobile,
            address=address,
        )
        messages.success(request, 'Your account is ready. Sign in to continue.')
        return redirect('open_signin')
    return HttpResponse("Invalid Request")

def open_signin(request):
    return render(request,"signin.html")

def signin(request):
    if request.method == 'POST':
        username = request.POST.get('name')
        password = request.POST.get('password')

        if not username or not password:
            messages.error(request, 'Invalid username or password.')
            return redirect('open_signin')

        customer = Customer.objects.filter(username=username).first()
        if customer is None or not check_password(password, customer.password):
            messages.error(request, 'Invalid username or password.')
            return redirect('open_signin')

        admin_account = Admin.objects.filter(customer=customer).first()
        is_admin_username = username.lower() == 'employer'
        if (admin_account is not None and not admin_account.is_approved) or (
            is_admin_username and admin_account is None
        ):
            messages.error(request, 'Administrator access is waiting for approval.')
            return redirect('open_signin')

        request.session.cycle_key()
        request.session['username'] = customer.username
        if is_admin_username:
            return redirect('admin_home')
        return redirect('jobseeker_home')
    return redirect('open_signin')
        
@admin_required
def admin_home(request):
    return render(request, 'admin_home.html', {
        'username': request.session['username'],
    })

def jobseeker_home(request):
    # Get all active jobs
    job = Job.objects.all()
    # Get logged-in username
    username = request.session.get('username')
    # Search fields
    q = request.GET.get('q', '')
    location = request.GET.get('location', '')
    skills = request.GET.get('skills', '')
    experience = request.GET.get('experience', '')
    employeement_type = request.GET.get('employeement_type', '')
    # Apply filters
    if q:
        job = job.filter(
            Q(job_title__icontains=q) |
            Q(company_name__icontains=q)
        )
    if location:
        job = job.filter(job_location__icontains=location)
    if skills:
        job = job.filter(required_skills__icontains=skills)
    if experience:
        job = job.filter(experienced_required__icontains=experience)
    if employeement_type:
        job = job.filter(employement_type=employeement_type)
    return render(request, 'jobseeker_home.html', {
        'job': job,
        'username': username,
        'q': q,
        'location': location,
        'skills': skills,
        'experience': experience,
        'employeement_type': employeement_type,
    })

def signout(request):
    request.session.flush()  # terminating session
    return redirect ('open_signin')

@admin_required
def open_add_job(request):
    return render(request,'add_job.html')

@admin_required
def add_job(request):
    if request.method == "POST":
        job_title = request.POST.get('job_title')
        company_name = request.POST.get('company_name')
        job_role = request.POST.get('job_role')
        employement_type = request.POST.get('employement_type')
        experienced_required = request.POST.get('experienced_required')
        job_location = request.POST.get('job_location')
        salary = request.POST.get('salary')
        no_of_openings = request.POST.get('no_of_openings')
        application_deadline = request.POST.get('application_deadline')
        job_status = request.POST.get('job_status')
        required_skills = request.POST.get('required_skills')
        apply_link = request.POST.get('apply_link')
        company_logo = request.POST.get('company_logo')
        job_description = request.POST.get('job_description')
        # Check whether the company already exists
        if Job.objects.filter(company_name__iexact=company_name).exists():
            return HttpResponse("Duplicate Company Name")
        else:
            Job.objects.create(
                job_title=job_title,
                company_name=company_name,
                job_role=job_role,
                employement_type=employement_type,
                experienced_required=experienced_required,
                job_location=job_location,
                salary=salary,
                no_of_openings=no_of_openings,
                application_deadline=application_deadline,
                job_status=job_status,
                required_skills=required_skills,
                apply_link=apply_link,
                company_logo=company_logo or '',
                job_description=job_description,
                # Assign the logged-in customer's record
                # customer = Customer.objects.get(username=request.user.username)
            )
            return HttpResponse("Job notification added Successfully")
    return render(request, 'add_job.html')

@admin_required
def show_job(request):
    job = Job.objects.all()
    return render(request,"show_job.html",{'job':job})

@admin_required
def open_update_job(request, job_id):
    try:
        job = Job.objects.get(id=job_id)
        return render(request,'update_job.html',{'job': job})
    except Job.DoesNotExist:
        return HttpResponse("Job not found!")

@admin_required
def update_job(request, job_id):
    if request.method == "POST":
        try:
            job = Job.objects.get(id=job_id)
            job.job_title = request.POST.get('job_title')
            job.company_name = request.POST.get('company_name')
            job.job_role = request.POST.get('job_role')
            job.employement_type = request.POST.get('employement_type')
            job.experienced_required = request.POST.get('experienced_required')
            job.job_location = request.POST.get('job_location')
            job.salary = request.POST.get('salary')
            job.no_of_openings = request.POST.get('no_of_openings')
            job.application_deadline = request.POST.get('application_deadline')
            job.job_status = request.POST.get('job_status')
            job.required_skills = request.POST.get('required_skills')
            job.apply_link = request.POST.get('apply_link')
            job.company_logo = request.POST.get('company_logo') or ''
            job.job_description = request.POST.get('job_description')
            # Save the updated job
            job.save()
            return HttpResponse("Job notification updated Successfully")
        except Job.DoesNotExist:
            return HttpResponse("Job not found!")
        
@admin_required
def delete_job(request, job_id):
    job = Job.objects.get(id=job_id)
    if request.method == "POST":
        job.delete()
        return redirect('show_job')
    return render(request, 'delete_job.html', {'job': job})

@admin_required
def manage_jobs(request,job_id):
    # Get the selected job
    selected_job = get_object_or_404(Job, id=job_id)
    # Get all jobs belonging to the selected company
    all_jobs = Job.objects.filter(
        company_name=selected_job.company_name).order_by('-id')
    # Search by job title
    search = request.GET.get('search', '')
    if search:
        all_jobs = all_jobs.filter(job_title__icontains=search)
    # Filter by location
    location = request.GET.get('location', '')
    if location:
        all_jobs = all_jobs.filter(job_location__icontains=location)
    # Filter by employment type
    employment = request.GET.get('employment', '')
    if employment:
        all_jobs = all_jobs.filter(employement_type=employment)
    # Filter by experience
    experience = request.GET.get('experience', '')
    if experience:
        all_jobs = all_jobs.filter(
            experienced_required__icontains=experience
        )
    # Filter by job status
    status = request.GET.get('status', '')
    if status:
        all_jobs = all_jobs.filter(job_status=status)
    # Company statistics (not affected by filters)
    company_all_jobs = Job.objects.filter(
        company_name=selected_job.company_name
    )
    total_jobs = company_all_jobs.count()
    active_jobs = company_all_jobs.filter(job_status='ACTIVE').count()
    inactive_jobs = company_all_jobs.filter(job_status='INACTIVE').count()
    # Job expiry alerts
    today = timezone.localdate()
    expiring_jobs = []
    for j in company_all_jobs:
        if j.application_deadline:
            deadline = j.application_deadline
            if hasattr(deadline, 'date'):
                deadline = deadline.date()
            days_left = (deadline - today).days
            if 0 <= days_left <= 3 and j.job_status == 'ACTIVE':
                expiring_jobs.append({
                    'job': j,
                    'days_left': days_left
                })
    context = {
        'company_name': selected_job.company_name,
        'jobs': all_jobs,
        'total_jobs': total_jobs,
        'active_jobs': active_jobs,
        'inactive_jobs': inactive_jobs,
        'expiring_jobs': expiring_jobs,
        'search': search,
        'location': location,
        'employment': employment,
        'experience': experience,
        'status': status,
    }
    return render(request, 'manage_job.html', context)
    
def job_detail(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    username = request.session.get('username')
    return render(request, 'job_detail.html', {'job': job,'username': username})
    
def save_job(request, job_id):
    if request.method == 'POST':
        username = request.session.get('username')
        if not username:
            return redirect('open_signin')
        customer = get_object_or_404(Customer,username=username)
        job = get_object_or_404(Job,id=job_id)
        SavedJob.objects.get_or_create(customer=customer,job=job)
        return redirect('saved_jobs')
    return redirect('jobseeker_home')

def saved_jobs(request):
    username = request.session.get('username')
    if not username:
        return redirect('open_signin')
    customer = get_object_or_404(Customer,username=username)
    saved_job_list = SavedJob.objects.filter(customer=customer).select_related('job').order_by('-saved_at')
    return render(request, 'saved_job.html', {'username': username,'saved_job_list': saved_job_list})

def remove_saved_job(request, saved_id):
    username = request.session.get('username')
    customer = get_object_or_404(Customer, username=username)
    saved_job = get_object_or_404(SavedJob,id=saved_id,customer=customer)
    saved_job.delete()
    return redirect('saved_jobs')

def apply_job(request, job_id):
    username = request.session.get('username')
    if not username:
        return redirect('open_signin')
    customer = get_object_or_404(Customer,username=username)
    job = get_object_or_404(Job, id=job_id)
    # Check whether already applied
    already_applied = AppliedJob.objects.filter(customer=customer,job=job).exists()
    if already_applied:
        messages.warning(request,'You have already applied for this job.')
        return redirect('applied_jobs')
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        qualification = request.POST.get('qualification')
        experience = request.POST.get('experience')
        cover_letter = request.POST.get('cover_letter')
        if not all([full_name,email,mobile,qualification]):
            messages.error(request,'Please fill all required fields.')
        else:
            AppliedJob.objects.create(customer=customer,job=job,full_name=full_name,email=email,mobile=mobile,qualification=qualification,experience=experience,cover_letter=cover_letter)
            messages.success(request,'Your job application was submitted successfully!')
            return redirect('applied_jobs')
    return render(request,'apply_job.html',{'job': job,'username': username,'customer': customer})

def applied_jobs(request):
    username = request.session.get('username')
    if not username:
        return redirect('open_signin')
    customer = get_object_or_404(Customer,username=username)
    applied_job_list = AppliedJob.objects.filter(customer=customer).select_related('job').order_by('-applied_at')
    return render(request,'myapplications.html',{'username': username,'applications': applied_job_list})

def myapplications(request):
    username = request.session.get('username')

    if not username:
        return redirect('open_signin')

    customer = Customer.objects.get(username=username)

    applications = AppliedJob.objects.filter(
        customer=customer
    ).select_related('job').order_by('-applied_at')

    return render(request, 'myapplications.html', {
        'applications': applications
    })
    
@admin_required
def view_applications(request, job_id=None):
    job = get_object_or_404(Job, id=job_id) if job_id is not None else None
    applications = AppliedJob.objects.select_related(
        'customer',
        'job',
    ).order_by('-applied_at')
    if job is not None:
        applications = applications.filter(job=job)

    return render(request, 'view_applications.html', {
        'job': job,
        'applications': applications,
        'application_count': applications.count(),
        'candidate_count': applications.values('customer_id').distinct().count(),
        'job_count': applications.values('job_id').distinct().count(),
    })