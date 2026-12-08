from django.contrib import admin
from .models import UserProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user','last_activity','fCommentWithDate')
    list_filter = ('last_activity',)
    ordering = ('last_activity',)

