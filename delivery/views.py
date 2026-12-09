from django.http import HttpResponse
from django.shortcuts import redirect, render, get_object_or_404
from django.db.models import Count, Q
from django.views.decorators.http import require_POST
from .models import Customer,JobNotification,Savedjob, AppliedJob
from django.contrib import messages
from django.utils import timezone
# Create your views here.
def index(request):
   return render(request, 'delivery/index.html')

def open_signup(request):
    return render(request, 'delivery/signup.html')
    
    
def signup(request):   
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        address = request.POST.get('address')
        try:
            Customer.objects.get(username=username)
            return HttpResponse("Duplicate username")
        except:
            Customer.objects.create(
                username=username,
                password=password,
                email=email,
                mobile=mobile,
                address=address
        )
    return render(request, 'delivery/signin.html')

def open_signin(request):
    return render(request, 'delivery/signin.html')

def signin(request):   
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
    try:
        Customer.objects.get(username=username,password=password)
        if username.lower()== "admin":
            return render(request,'delivery/admin_home.html' )  
           # return HttpResponse("ADMIN LOGIN SUCCESFULL")
        else:
            jobs = JobNotification.objects.all()
            return render(request,'delivery/Job_seeker.html', {"job": jobs,"username":username} )
           # return HttpResponse("JOB SEEKER LOGIN SUCCESFUL")
    except Customer.DoesNotExist:
        return HttpResponse("Please signup before signin")

def signout(request):
    request.session.flush()
    return redirect('open_signin')

def open_add_job(request):
    return render(request, "delivery/add_job.html")

def add_job(request):

    if request.method == 'POST':

        job_title = request.POST.get('job_title')
        company_name = request.POST.get('company_name')
        job_description = request.POST.get('job_description')
        job_role = request.POST.get('job_role')
        required_skills = request.POST.get('required_skills')
        experience_required = request.POST.get('experience_required')
        job_location = request.POST.get('job_location')
        employment_type = request.POST.get('employment_type')
        salary_package = request.POST.get('salary_package')
        number_of_openings = request.POST.get('number_of_openings')
        application_deadline = request.POST.get('application_deadline')
        apply_link = request.POST.get('apply_link')
        job_status = request.POST.get('job_status')
        company_logo = request.POST.get('company_logo')
        if application_deadline < timezone.localdate().isoformat():

         messages.error(request,"Application deadline cannot be a past date!")

         return redirect('open_add_job')

        JobNotification.objects.create(

            job_title=job_title,
            company_name=company_name,
            job_description=job_description,
            job_role=job_role,
            required_skills=required_skills,
            experience_required=experience_required,
            job_location=job_location,
            employment_type=employment_type,
            salary_package=salary_package,
            number_of_openings=number_of_openings,
            application_deadline=application_deadline,
            apply_link=apply_link,
            job_status=job_status,
            company_logo=company_logo

        )

        messages.success(request,f"{job_title} at {company_name} has been posted successfully!")

        return redirect('open_add_job')
    return render(request, 'delivery/add_job.html')

# def admin_home(request):
#     return render(request,'delivery/admin_home.html')

def admin_home(request):

    close_expired_jobs()

    jobs = JobNotification.objects.all()

    companies = []

    total_jobs = 0

    active_jobs = 0

    closed_jobs = 0

    for job in jobs:

        total_jobs = total_jobs + 1

        if job.company_name not in companies:

            companies.append(job.company_name)

        if job.job_status == "Active":

            active_jobs = active_jobs + 1

        elif job.job_status == "Closed":

            closed_jobs = closed_jobs + 1

    total_companies = len(companies)

    recent_jobs = JobNotification.objects.order_by('-posted_date')[:5]

    return render(request, 'delivery/admin_home.html',
                  {
                      'total_companies': total_companies,
                      'total_jobs': total_jobs,
                      'active_jobs': active_jobs,
                      'closed_jobs': closed_jobs,
                      'recent_jobs': recent_jobs
                  })

def show_job(request):
    close_expired_jobs()
    jobs = JobNotification.objects.all()
    return render(request,'delivery/show_job.html', {'jobList': jobs})

def open_update_job(request,job_id):
    try:
        job=JobNotification.objects.get(id=job_id)
        return render(request,'delivery/update_job.html',{'job':job})
    except JobNotification.DoesNotExist:
        return HttpResponse("Job Not Found.")

def update_job(request, job_id):
    try:
        job = JobNotification.objects.get(id=job_id)
        if request.method == 'POST':
            job.job_title = request.POST.get('job_title')
            job.company_name = request.POST.get('company_name')
            job.job_description = request.POST.get('job_description')
            job.job_role = request.POST.get('job_role')
            job.required_skills = request.POST.get('required_skills')
            job.experience_required = request.POST.get('experience_required')
            job.job_location = request.POST.get('job_location')
            job.employment_type = request.POST.get('employment_type')
            job.salary_package = request.POST.get('salary_package')
            job.number_of_openings = request.POST.get('number_of_openings')
            job.application_deadline = request.POST.get('application_deadline')
            job.apply_link = request.POST.get('apply_link')

            # Save the updated job notification
            job.save()
            return redirect('show_job')
    except JobNotification.DoesNotExist:
        return HttpResponse("Job not found.")
    
def delete_job(request, job_id):
    try:
        job = JobNotification.objects.get(id=job_id)
        job.delete()
        return redirect('show_job')


    except JobNotification.DoesNotExist:
        return HttpResponse("Job not found.")

def show_companies(request):

    jobs = JobNotification.objects.all()

    company_names = []

    companies = []

    for job in jobs:

        if job.company_name:

            if job.company_name not in company_names:

                company_names.append(job.company_name)

    for company_name in company_names:

        company_jobs = JobNotification.objects.filter(
            company_name=company_name
        )

        total_roles = 0
        active_jobs = 0
        closed_jobs = 0

        for job in company_jobs:

            total_roles = total_roles + 1

            if job.job_status == "Active":

                active_jobs = active_jobs + 1

            elif job.job_status == "Closed":

                closed_jobs = closed_jobs + 1

        company = {
            'company_name': company_name,
            'total_roles': total_roles,
            'active_jobs': active_jobs,
            'closed_jobs': closed_jobs
        }

        companies.append(company)

    total_companies = len(companies)

    return render(request, 'delivery/companies.html',
                  {
                      'companies': companies,
                      'total_companies': total_companies
                  })

def company_jobs(request, company_name):

    jobs = JobNotification.objects.filter(
        company_name=company_name
    )

    total_roles = 0
    active_jobs = 0
    closed_jobs = 0

    for job in jobs:

        total_roles = total_roles + 1

        if job.job_status == "Active":

            active_jobs = active_jobs + 1

        elif job.job_status == "Closed":

            closed_jobs = closed_jobs + 1

    return render(request, 'delivery/company_jobs.html',
                  {'jobList': jobs,
                   'company_name': company_name,
                   'total_roles': total_roles,
                   'active_jobs': active_jobs,
                   'closed_jobs': closed_jobs})

def add_company_job(request, company_name):

    if request.method == 'POST':

        job_title = request.POST.get('job_title')
        job_description = request.POST.get('job_description')
        job_role = request.POST.get('job_role')
        required_skills = request.POST.get('required_skills')
        experience_required = request.POST.get('experience_required')
        job_location = request.POST.get('job_location')
        employment_type = request.POST.get('employment_type')
        salary_package = request.POST.get('salary_package')
        number_of_openings = request.POST.get('number_of_openings')
        application_deadline = request.POST.get('application_deadline')
        apply_link = request.POST.get('apply_link')
        job_status = request.POST.get('job_status')
        company_logo = request.POST.get('company_logo')

        JobNotification.objects.create(

            job_title=job_title,
            company_name=company_name,
            job_description=job_description,
            job_role=job_role,
            required_skills=required_skills,
            experience_required=experience_required,
            job_location=job_location,
            employment_type=employment_type,
            salary_package=salary_package,
            number_of_openings=number_of_openings,
            application_deadline=application_deadline,
            apply_link=apply_link,
            job_status=job_status,
            company_logo=company_logo

        )

    return redirect('company_jobs', company_name=company_name)

def update_company_job(request, job_id):

    job = JobNotification.objects.get(id=job_id)

    if request.method == 'POST':

        job.job_title = request.POST.get('job_title')
        job.job_description = request.POST.get('job_description')
        job.job_role = request.POST.get('job_role')
        job.required_skills = request.POST.get('required_skills')
        job.experience_required = request.POST.get('experience_required')
        job.job_location = request.POST.get('job_location')
        job.employment_type = request.POST.get('employment_type')
        job.salary_package = request.POST.get('salary_package')
        job.number_of_openings = request.POST.get('number_of_openings')
        job.application_deadline = request.POST.get('application_deadline')
        job.apply_link = request.POST.get('apply_link')
        job.job_status = request.POST.get('job_status')
        job.company_logo = request.POST.get('company_logo')

        job.save()

    return redirect('company_jobs', company_name=job.company_name)

def delete_company_job(request, job_id):

    try:

        job = JobNotification.objects.get(id=job_id)

        company_name = job.company_name

        if request.method == 'POST':

            job.delete()

        return redirect('company_jobs',
                        company_name=company_name)

    except JobNotification.DoesNotExist:

        return HttpResponse("Job not found")

def view_details(request,job_id,username):
    job=get_object_or_404(JobNotification,id=job_id)
    
    return render(request,'delivery/view_details.html',{'job': job, 'username': username})

# def save_job(request,job_id,username):
#     job=get_object_or_404(JobNotification,id=job_id)
#     customer=get_object_or_404(Customer,username=username)
#     customer.saved_jobs.add(job)
#     customer.save()

#     return redirect('saved_jobs',username=username)

def save_job(request, job_id, username):

    job = get_object_or_404(JobNotification, id=job_id)

    customer = get_object_or_404(Customer, username=username)

    Savedjob.objects.get_or_create(
        customer=customer,
        job=job
    )

    return redirect('view_details', job_id=job_id, username=username)

def job_seeker_home(request, username):
    close_expired_jobs()

    jobs = JobNotification.objects.all()

    return render(request, 'delivery/job_seeker.html',
                  {'username': username, 'job': jobs})  

def saved_jobs(request,username):
    customer=get_object_or_404(Customer,username=username)
    saved_entries=customer.saved_jobs.all()
    return render(request,'delivery/saved_jobs.html',{'saved_entries': saved_entries,'username':username})

def remove_saved_job(request,saved_id,username):
    saved_job=get_object_or_404(Savedjob,id=saved_id)
    saved_job.delete()
    return redirect('saved_jobs',username=username)


def apply_job(request, job_id, username):

    customer = get_object_or_404(Customer, username=username)

    job = get_object_or_404(JobNotification, id=job_id)

    if request.method == 'POST':
        if job.job_status == "Closed":

            return HttpResponse(
                "Application deadline is over. You cannot apply for this job."
            )


        AppliedJob.objects.get_or_create(
            customer=customer,
            job=job
        )

        return redirect('applied_jobs', username=username)

    return redirect('job_seeker_home', username=username)

def applied_jobs(request, username):

    customer = get_object_or_404(Customer, username=username)

    applied_entries = customer.applied_jobs.all()

    return render(request, 'delivery/applied_jobs.html',{'applied_entries': applied_entries,'username': username})

def close_expired_jobs():

    today = timezone.localdate()

    jobs = JobNotification.objects.all()

    for job in jobs:

        if job.application_deadline is not None:

            if job.application_deadline < today:

                if job.job_status == "Active":

                    job.job_status = "Closed"

                    job.save()