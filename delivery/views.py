from django.http import HttpResponse,JsonResponse
from django.shortcuts import redirect, render, get_object_or_404
from django.db.models import Count, Q
from django.views.decorators.http import require_POST
from .models import Customer,JobNotification,Savedjob, AppliedJob
from django.contrib import messages
from django.utils import timezone
import re
import requests

ARBEITNOW_API_URL = "https://arbeitnow.com/api/job-board-api"

OLLAMA_API_URL = "http://localhost:11434/api/chat"

def live_jobs(request, username):

    jobs = []
    error = ""

    try:
        response = requests.get(ARBEITNOW_API_URL, timeout=10)

        if response.status_code == 200:

            data = response.json()

            jobs = data.get('data', [])

        else:
            error = "Unable to fetch job opportunities."

    except requests.RequestException:
        error = "Unable to connect to the Job API."

    return render(request, 'delivery/live_jobs.html', {
        'jobs': jobs,
        'username': username,
        'error': error
    })

# Create your views here.
def index(request):
   return render(request, 'delivery/index.html')

def open_signup(request):
    return render(request, 'delivery/signup.html')
    
    
def signup(request):   
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        if username.lower() == 'admin':
            messages.error( request,"This username is reserved. Please choose another username.")
            return redirect('open_signup')
      

        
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

# def signin(request):   
#     if request.method == 'POST':
#         username = request.POST.get('username')
#         password = request.POST.get('password')
#     try:
#         Customer.objects.get(username=username,password=password)
#         if username.lower()== "admin":
#             return render(request,'delivery/admin_home.html' )  
#            # return HttpResponse("ADMIN LOGIN SUCCESFULL")
#         else:
#             jobs = JobNotification.objects.all()
#             return render(request,'delivery/Job_seeker.html', {"job": jobs,"username":username} )
#            # return HttpResponse("JOB SEEKER LOGIN SUCCESFUL")
#     except Customer.DoesNotExist:
#         messages.error(request, "Invalid username or password. Please sign up if you don't have an account.")
#         return redirect('open_signin')

def signin(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        try:

            customer = Customer.objects.get(
                username=username,
                password=password
            )

            request.session.cycle_key()

            request.session['username'] = customer.username

            if customer.username.lower() == 'admin':

                request.session['is_admin'] = True

                return redirect('admin_home')

            else:

                request.session['is_admin'] = False

                return redirect(
                    'job_seeker_home',
                    username=customer.username
                )

        except Customer.DoesNotExist:

            messages.error(
                request,
                "Invalid username or password. Please sign up if you don't have an account."
            )

            return redirect('open_signin')

    return render(request, 'delivery/signin.html')

def signout(request):
    request.session.flush()
    return redirect('open_signin')

def open_add_job(request):
    if request.session.get('is_admin') != True:
        return HttpResponse("Access Denied", status=403)
    return render(request, "delivery/add_job.html")

def add_job(request):
    if request.session.get('is_admin') != True:
            return HttpResponse("Access Denied", status=403)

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
    if request.session.get('is_admin') != True:
        return HttpResponse("Access Denied", status=403)

    # close_expired_jobs()

    # jobs = JobNotification.objects.all()

    # companies = []

    # total_jobs = 0

    # active_jobs = 0

    # closed_jobs = 0

    # for job in jobs:

    #     total_jobs = total_jobs + 1

    #     if job.company_name not in companies:

    #         companies.append(job.company_name)

    #     if job.job_status == "Active":

    #         active_jobs = active_jobs + 1

    #     elif job.job_status == "Closed":

    #         closed_jobs = closed_jobs + 1

    # total_companies = len(companies)

    # recent_jobs = JobNotification.objects.order_by('-posted_date')[:5]

    # return render(request, 'delivery/admin_home.html',
    #               {
    #                   'total_companies': total_companies,
    #                   'total_jobs': total_jobs,
    #                   'active_jobs': active_jobs,
    #                   'closed_jobs': closed_jobs,
    #                   'recent_jobs': recent_jobs
    #               })
    close_expired_jobs()

    total_users = Customer.objects.exclude(
        username__iexact="admin"
    ).count()

    total_jobs = JobNotification.objects.count()

    active_jobs = JobNotification.objects.filter(
        job_status="Active"
    ).count()

    closed_jobs = JobNotification.objects.filter(
        job_status="Closed"
    ).count()

    total_applications = AppliedJob.objects.count()

    shortlisted = AppliedJob.objects.filter(
        status="Shortlisted"
    ).count()

    rejected = AppliedJob.objects.filter(
        status="Rejected"
    ).count()

    under_review = AppliedJob.objects.filter(
        status="Under Review"
    ).count()

    return render(request, 'delivery/admin_home.html', {
        'total_users': total_users,
        'total_jobs': total_jobs,
        'active_jobs': active_jobs,
        'closed_jobs': closed_jobs,
        'total_applications': total_applications,
        'shortlisted': shortlisted,
        'rejected': rejected,
        'under_review': under_review
    })
def show_job(request):
    if request.session.get('is_admin') != True:
        return HttpResponse("Access Denied", status=403)
    close_expired_jobs()
    jobs = JobNotification.objects.all()
    return render(request,'delivery/show_job.html', {'jobList': jobs})

def open_update_job(request,job_id):
    if request.session.get('is_admin') != True:
        return HttpResponse("Access Denied", status=403)
    try:
        job=JobNotification.objects.get(id=job_id)
        return render(request,'delivery/update_job.html',{'job':job})
    except JobNotification.DoesNotExist:
        return HttpResponse("Job Not Found.")

def update_job(request, job_id):
    if request.session.get('is_admin') != True:
        return HttpResponse("Access Denied", status=403)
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
    if request.session.get('is_admin') != True:
        return HttpResponse("Access Denied", status=403)
    try:
        job = JobNotification.objects.get(id=job_id)
        job.delete()
        return redirect('show_job')


    except JobNotification.DoesNotExist:
        return HttpResponse("Job not found.")

def show_companies(request):
    if request.session.get('is_admin') != True:
        return HttpResponse("Access Denied", status=403)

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
    if request.session.get('is_admin') != True:
        return HttpResponse("Access Denied", status=403)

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

    if request.session.get('is_admin') != True:
        return HttpResponse("Access Denied", status=403)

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
    if request.session.get('is_admin') != True:
        return HttpResponse("Access Denied", status=403)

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
    if request.session.get('is_admin') != True:
        return HttpResponse("Access Denied", status=403)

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
    if request.session.get('username') != username:
            return HttpResponse("Access Denied", status=403)
    if request.session.get('is_admin') == True:
        return HttpResponse("Access Denied", status=403)

    job = get_object_or_404(JobNotification, id=job_id)

    customer = get_object_or_404(Customer, username=username)

    Savedjob.objects.get_or_create(
        customer=customer,
        job=job
    )

    return redirect('view_details', job_id=job_id, username=username)

def job_seeker_home(request, username):
    if request.session.get('username') != username:
        return HttpResponse("Access Denied", status=403)
    if request.session.get('is_admin') == True:
        return HttpResponse("Access Denied", status=403)
    close_expired_jobs()

    jobs = JobNotification.objects.all()

    return render(request, 'delivery/job_seeker.html',
                  {'username': username, 'job': jobs})  

def saved_jobs(request,username):
    if request.session.get('username') != username:
            return HttpResponse("Access Denied", status=403)
    if request.session.get('is_admin') == True:
        return HttpResponse("Access Denied", status=403)
    customer=get_object_or_404(Customer,username=username)
    saved_entries=customer.saved_jobs.all()
    return render(request,'delivery/saved_jobs.html',{'saved_entries': saved_entries,'username':username})

def remove_saved_job(request,saved_id,username):
    if request.session.get('username') != username:
            return HttpResponse("Access Denied", status=403)
    if request.session.get('is_admin') == True:
        return HttpResponse("Access Denied", status=403)
    saved_job=get_object_or_404(Savedjob,id=saved_id)
    saved_job.delete()
    return redirect('saved_jobs',username=username)


def apply_job(request, job_id, username):
    if request.session.get('username') != username:
            return HttpResponse("Access Denied", status=403)
    if request.session.get('is_admin') == True:
        return HttpResponse("Access Denied", status=403)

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
    if request.session.get('username') != username:
            return HttpResponse("Access Denied", status=403)
    if request.session.get('is_admin') == True:
        return HttpResponse("Access Denied", status=403)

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


def manage_applications(request):
    if request.session.get('is_admin') != True:
        return HttpResponse("Access Denied", status=403)

    applications = AppliedJob.objects.all()

    total_applications = applications.count()

    applicants = []

    for application in applications:

        if application.customer_id not in applicants:

            applicants.append(application.customer_id)

    total_applicants = len(applicants)

    return render(request, 'delivery/manage_applications.html', {
        'applications': applications,
        'total_applications': total_applications,
        'total_applicants': total_applicants
    })  

def update_application_status(request, application_id):
    if request.session.get('is_admin') != True:
            return HttpResponse("Access Denied", status=403)

    print("Session Data:", dict(request.session))
    print("Username:", request.session.get('username'))
    print("Is Admin:", request.session.get('is_admin'))


    if request.session.get('is_admin') != True:
        return HttpResponse("Access Denied", status=403)

    if request.method == 'POST':

        application = get_object_or_404(
            AppliedJob,
            id=application_id
        )

        status = request.POST.get('status')

        allowed_statuses = [
            'Submitted',
            'Under Review',
            'Shortlisted',
            'Rejected'
        ]

        if status in allowed_statuses:

            application.status = status

            application.save()

            messages.success(
                request,
                "Application status updated successfully!"
            )

        else:

            messages.error(
                request,
                "Invalid application status."
            )

    return redirect('manage_applications')

def open_chatbot(request):

    if not request.session.get("username"):

        return HttpResponse("Please sign in first.", status=403)

    return render(request, 'delivery/chatbot.html')


def get_job_context(question):

    today = timezone.localdate()

    jobs = JobNotification.objects.filter(
        job_status="Active"
    ).order_by("-posted_date")

    question = question.lower()

    question = question.replace("bangalore", "bengaluru")
    question = question.replace("freshers", "fresher")

    words = re.findall(r"\w+", question)

    ignored_words = [
        "show", "give", "find", "tell", "me",
        "jobs", "job", "available", "are",
        "there", "any", "the", "for", "with",
        "and", "in", "please", "looking", "want",
        "jobnexa", "is", "can", "you", "get",
        "requiring", "active", "currently",
        "at", "list", "which", "companies",
        "company", "of", "all", "some", "a",
        "an", "openings", "vacancies", "vacancy",
        "hiring", "opportunities"
    ]

    search_words = []

    matched_jobs = []

    for word in words:

        if word not in ignored_words and len(word) >= 2:

            search_words.append(word)

    for job in jobs:

        # Exclude expired jobs

        if job.application_deadline is not None:

            if job.application_deadline < today:

                continue

        job_details = (
            job.job_title + " " +
            job.company_name + " " +
            job.job_role + " " +
            job.required_skills + " " +
            job.job_location + " " +
            job.experience_required + " " +
            job.employment_type
        ).lower()

        job_details = job_details.replace(
            "bangalore", "bengaluru"
        )

        match_count = 0

        for word in search_words:

            if word in job_details:

                match_count += 1

        if match_count == len(search_words):

            matched_jobs.append(job)

    # No matching jobs

    if not matched_jobs:

        return (
            "Sorry! I couldn't find any matching active "
            "jobs in JobNexa.\n\n"
            "Try searching using a different skill, "
            "company or location."
        )

    # Prepare response directly from database

    answer = (
        f"I found {len(matched_jobs)} matching "
        f"job(s) in JobNexa.\n\n"
    )

    for index, job in enumerate(matched_jobs[:10], start=1):

        answer += f"""
{index}. {job.job_title}

Company: {job.company_name}
Role: {job.job_role}
Location: {job.job_location}
Skills: {job.required_skills}
Experience: {job.experience_required}
Salary: {job.salary_package}
Openings: {job.number_of_openings}
Employment: {job.employment_type}
Deadline: {job.application_deadline or "Not specified"}

-----------------------------

"""

    if len(matched_jobs) > 10:

        answer += "Showing the first 10 matching jobs.\n\n"

    answer += (
        "Visit your JobNexa dashboard to view "
        "complete job details and apply."
    )

    return answer



def chatbot_response(request):

    # Check authentication

    if not request.session.get("username"):

        return JsonResponse({
            "answer": "Please sign in to use the AI Assistant."
        }, status=403)

    if request.method == "POST":

        question = request.POST.get(
            "question", ""
        ).strip()

        if not question:

            return JsonResponse({
                "answer": "Please enter a question."
            }, status=400)

        if len(question) > 1000:

            return JsonResponse({
                "answer": "Please enter a shorter question."
            }, status=400)

        # ==================================
        # INTENT DETECTION
        # ==================================

        question_lower = question.lower()

        job_keywords = [
            "jobs",
            "job openings",
            "vacancy",
            "vacancies",
            "hiring",
            "available job",
            "job opportunities",
            "job listings"
        ]

        search_keywords = [
            "show",
            "find",
            "list",
            "search",
            "available",
            "give",
            "looking",
            "any",
            "which",
            "hiring"
        ]

        is_job_search = False

        for job_word in job_keywords:

            if job_word in question_lower:

                for search_word in search_keywords:

                    if search_word in question_lower:

                        is_job_search = True

                        break

            if is_job_search:

                break

        # ==================================
        # DATABASE RESPONSE
        # ==================================

        if is_job_search:

            answer = get_job_context(question)

            return JsonResponse({
                "answer": answer
            })

        # ==================================
        # SLM RESPONSE
        # ==================================

        data = {

            "model": "llama3.2:3b",

            "messages": [

                {
                    "role": "system",

                    "content": """
                    You are JobNexa AI Assistant.

                    You are a professional career assistant.

                    Help users with:

                    - Career guidance
                    - Interview preparation
                    - Technical skills
                    - Programming concepts
                    - Resume guidance
                    - Learning roadmaps

                    Explain concepts in simple language.

                    You do not have direct access to the
                    JobNexa database.

                    Never generate fictional job vacancies,
                    company hiring information, application
                    deadlines or current job openings.

                    If the user wants current vacancies,
                    ask them to search using JobNexa.

                    Keep answers clear and conversational.

                    Use plain text without Markdown symbols.
                    """
                },

                {
                    "role": "user",
                    "content": question
                }
            ],

            "stream": False,

            "options": {
                "temperature": 0.2,
                "num_predict": 500
            }
        }

        try:

            response = requests.post(
                OLLAMA_API_URL,
                json=data,
                timeout=120
            )

            if response.status_code == 200:

                result = response.json()

                answer = result["message"]["content"]

                answer = answer.replace("**", "")
                answer = answer.replace("###", "")
                answer = answer.replace("##", "")

                return JsonResponse({
                    "answer": answer
                })

            else:

                return JsonResponse({
                    "answer": "Unable to generate a response."
                }, status=502)

        except requests.exceptions.Timeout:

            return JsonResponse({
                "answer": "The AI Assistant is taking too long to respond."
            }, status=504)

        except requests.exceptions.RequestException:

            return JsonResponse({
                "answer": "AI Assistant is unavailable. Please check Ollama."
            }, status=503)

        except (KeyError, ValueError, TypeError):

            return JsonResponse({
                "answer": "Invalid response received from the AI model."
            }, status=502)

    return JsonResponse({
        "answer": "Invalid request."
    }, status=405)