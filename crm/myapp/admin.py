from django.contrib import admin
from .models import *

admin.site.register([User, Category, Course, Enrollment, Grade, Comment])

