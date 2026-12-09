from django.urls import path
from .import views
urlpatterns = [
    path('',views.index),
    path('open_signup',views.open_signup, name="open_signup"),
    path('signup',views.signup, name="signup"),
    path('open_signin',views.open_signin, name="open_signin"),
    path('signin',views.signin, name="signin"),
    path('signout',views.signout, name="signout"),
    path('open_add_job',views.open_add_job, name="open_add_job"),
    path('add_job',views.add_job, name="add_job"),
    path('admin_home',views.admin_home, name="admin_home"),
    path('show_job',views.show_job, name="show_job"),
    path('open_update_job/<int:job_id>',views.open_update_job, name="open_update_job"),
    path('update_job/<int:job_id>',views.update_job, name="update_job"),
    path('delete_job/<int:job_id>',views.delete_job, name="delete_job"),
    path('show_companies', views.show_companies, name="show_companies"),
    path('company_jobs/<str:company_name>', views.company_jobs, name="company_jobs"),
    path('add_company_job/<str:company_name>', views.add_company_job, name="add_company_job"),
    path('update_company_job/<int:job_id>',views.update_company_job,name="update_company_job"),
    path('delete_company_job/<int:job_id>', views.delete_company_job, name="delete_company_job"),
    path('view_details/<int:job_id>/<str:username>', views.view_details, name="view_details"),
    path('save_job/<int:job_id>/<str:username>', views.save_job, name="save_job"),
    path('job_seeker_home/<str:username>', views.job_seeker_home, name="job_seeker_home"),
    path('saved_jobs/<str:username>/', views.saved_jobs, name="saved_jobs"),
    path('remove_saved_job/<int:saved_id>/<str:username>', views.remove_saved_job, name="remove_saved_job"),
    path('apply_job/<int:job_id>/<str:username>',views.apply_job, name='apply_job'),
    path('applied_jobs/<str:username>',views.applied_jobs, name='applied_jobs'),
       


    

]
