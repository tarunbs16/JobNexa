from django.contrib import admin

from .models import Customer
from .models import JobNotification,Savedjob,AppliedJob



# Register your models here.
admin.site.register(Customer)
admin.site.register(JobNotification)
admin.site.register(Savedjob)
admin.site.register(AppliedJob)