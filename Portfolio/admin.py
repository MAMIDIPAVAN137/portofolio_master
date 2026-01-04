from django.contrib import admin
from django.utils.html import format_html
from .models import (
    SiteSetting, HeroSection, AboutMini, AboutFull,
    Skill, Certificate, Achievement, Internship,
    Technology, Project, ProjectComment, ProjectLike,
    GalleryItem, GalleryLike, GalleryComment,
    Message, Feedback, SocialLink, SiteVisit,
     CustomProfile
)

# -------------------------------
# GALLERY INLINE CLASSES
# -------------------------------

class GalleryLikeInline(admin.TabularInline):
    model = GalleryLike
    extra = 0
    readonly_fields = ['user', 'liked_at']

class GalleryCommentInline(admin.TabularInline):
    model = GalleryComment
    extra = 0
    readonly_fields = ['user', 'comment', 'commented_at']

# -------------------------------
# GALLERY ADMIN
# -------------------------------

@admin.register(GalleryItem)
class GalleryItemAdmin(admin.ModelAdmin):
    list_display = ['title', 'media_type', 'category', 'preview', 'uploaded_at']
    list_filter = ['media_type', 'category']
    search_fields = ['title', 'category']
    date_hierarchy = 'uploaded_at'
    inlines = [GalleryLikeInline, GalleryCommentInline]

    def preview(self, obj):
        if obj.media_type == 'image':
            return format_html('<img src="{}" width="100" height="70" style="object-fit: cover;" />', obj.file.url)
        elif obj.media_type == 'video':
            return format_html('<video width="100" height="70" controls><source src="{}"></video>', obj.file.url)
        return "N/A"
    preview.short_description = 'Preview'

@admin.register(GalleryLike)
class GalleryLikeAdmin(admin.ModelAdmin):
    list_display = ['user', 'item', 'liked_at']
    search_fields = ['user__username', 'item__title']
    list_filter = ['liked_at']

@admin.register(GalleryComment)
class GalleryCommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'item', 'comment', 'commented_at']
    search_fields = ['user__username', 'item__title', 'comment']
    list_filter = ['commented_at']


# -------------------------------
# REST OF YOUR MODELS (as before)
# -------------------------------

@admin.register(SiteSetting)
class SiteSettingAdmin(admin.ModelAdmin):
    list_display = ['id', 'theme_mode']

@admin.register(HeroSection)
class HeroSectionAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'name']

@admin.register(AboutMini)
class AboutMiniAdmin(admin.ModelAdmin):
    list_display = ['id', 'satisfied_clients', 'done_projects']

@admin.register(AboutFull)
class AboutFullAdmin(admin.ModelAdmin):
    list_display = ['id', 'description']

@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name', 'percentage']

@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ['title', 'tech_used']

@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ['title']

@admin.register(Internship)
class InternshipAdmin(admin.ModelAdmin):
    list_display = ['title', 'start_date', 'end_date', 'still_continuing']
    list_filter = ['still_continuing']

@admin.register(Technology)
class TechnologyAdmin(admin.ModelAdmin):
    list_display = ['name']

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'created_at']
    list_filter = ['category']
    search_fields = ['title']
    date_hierarchy = 'created_at'

@admin.register(ProjectComment)
class ProjectCommentAdmin(admin.ModelAdmin):
    list_display = ['project', 'user', 'comment', 'created_at']
    search_fields = ['project__title', 'user__username', 'comment']

@admin.register(ProjectLike)
class ProjectLikeAdmin(admin.ModelAdmin):
    list_display = ['project', 'user']
    search_fields = ['project__title', 'user__username']

from django.contrib import admin
from .models import Message, SocialLink

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'sent_at', 'is_read']
    search_fields = ['name', 'email', 'subject']

@admin.register(SocialLink)
class SocialLinkAdmin(admin.ModelAdmin):
    list_display = ['platform', 'url']


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['name', 'rating', 'created_at']
    search_fields = ['name', 'rating']


@admin.register(SiteVisit)
class SiteVisitAdmin(admin.ModelAdmin):
    list_display = ['date', 'ip_address', 'user']
    search_fields = ['ip_address', 'user__username']
    date_hierarchy = 'date'


@admin.register(CustomProfile)
class CustomProfileAdmin(admin.ModelAdmin):
    list_display = ['get_full_name', 'gender', 'phone']

    def get_full_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}"

    get_full_name.short_description = 'Full Name'
