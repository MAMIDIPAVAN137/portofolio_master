from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import (
    CustomProfile, Message, Feedback, ProjectComment, ProjectLike, Project,
    GalleryItem, GalleryLike, HeroSection, AboutMini, AboutFull, Skill,
    Certificate, Achievement, Internship, Technology, SocialLink, SiteSetting,
    SiteVisit,  GalleryComment,OtherContent, Education
)

# -------------------------------
# AUTH + PROFILE
# -------------------------------
class RegisterForm(UserCreationForm):
    full_name = forms.CharField(max_length=100)
    gender = forms.ChoiceField(choices=[('Male', 'Male'), ('Female', 'Female')])
    phone = forms.CharField(max_length=15)
    profile_image = forms.ImageField(required=False)

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2', 'email']


class LoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)


# -------------------------------
# PROFILE EXTRA
# -------------------------------
class CustomProfileForm(forms.ModelForm):
    class Meta:
        model = CustomProfile
        fields = ['gender', 'phone', 'image']  # ✅ fixed field names


# -------------------------------
# CONTACT, FEEDBACK, COMMENTS
# -------------------------------
class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['name', 'email', 'phone', 'subject', 'message']



class SocialLinkForm(forms.ModelForm):
    class Meta:
        model = SocialLink
        fields = ['platform', 'url', 'icon']
# ✅ icon included


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['name', 'comment', 'rating', 'image']


class ProjectCommentForm(forms.ModelForm):
    class Meta:
        model = ProjectComment
        fields = ['comment']


# -------------------------------
# LIKE FORMS
# -------------------------------
class ProjectLikeForm(forms.ModelForm):
    class Meta:
        model = ProjectLike
        fields = []


class GalleryLikeForm(forms.ModelForm):
    class Meta:
        model = GalleryLike
        fields = []


# -------------------------------
# DASHBOARD UPLOAD FORMS
# -------------------------------

# General Settings

class SiteSettingForm(forms.ModelForm):
    class Meta:
        model = SiteSetting
        fields = ['logo', 'theme_mode']


class HeroSectionForm(forms.ModelForm):
    class Meta:
        model = HeroSection
        fields = ['hero_image', 'title', 'name', 'resume', 'explore_text']


class AboutMiniForm(forms.ModelForm):
    class Meta:
        model = AboutMini
        fields = ['about_text', 'image', 'satisfied_clients', 'done_projects']



class AboutFullForm(forms.ModelForm):
    class Meta:
        model = AboutFull
        fields = ['description', 'image', 'background_image']


# About Section
class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ['name', 'percentage', 'category']


class CertificateForm(forms.ModelForm):
    class Meta:
        model = Certificate
        fields = ['title', 'tech_used', 'file']


class InternshipForm(forms.ModelForm):
    class Meta:
        model = Internship
        fields = ['organization', 'role', 'start_date', 'end_date', 'still_continuing', 'proof']



class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        fields = ['institution', 'degree', 'duration', 'score']


# Tools
class TechnologyForm(forms.ModelForm):
    class Meta:
        model = Technology
        fields = ['name', 'icon']


# Projects
class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['title', 'category', 'image', 'video', 'description', 'project_file', 'live_link']


# Gallery
class GalleryItemForm(forms.ModelForm):
    class Meta:
        model = GalleryItem
        fields = ['title', 'description', 'file']


class GalleryCommentForm(forms.ModelForm):
    class Meta:
        model = GalleryComment
        fields = ['comment']


# Analytics Upload (optional by admin)

# forms.py
class OtherContentForm(forms.ModelForm):
    class Meta:
        model = OtherContent
        fields = ['title', 'subtitle', 'content', 'image', 'file', 'display_type', 'table_columns']

class AchievementForm(forms.ModelForm):
    class Meta:
        model = Achievement
        fields = ['title', 'description']

        
