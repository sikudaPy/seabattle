from django.contrib import admin
from .models import UserProfile, ChatMessage

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user','last_activity','fCommentWithDate')
    list_filter = ('last_activity',)
    ordering = ('last_activity',)

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('user','datetime','message')
