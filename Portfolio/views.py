from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.conf import settings
from django.db.models import Q, Count
from datetime import date, datetime
from io import BytesIO
import csv

from .forms import MessageForm
from .models import SocialLink, Message
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages
from django.shortcuts import render, redirect

# Models
from django.contrib.auth.models import User
from .models import (
    CustomProfile, SiteVisit, Message, SocialLink,
    HeroSection, AboutMini, AboutFull, Technology, Skill,
    Certificate, Achievement, Project, ProjectLike, ProjectComment,
    Internship, Feedback, GalleryItem, GalleryLike, GalleryComment,
    OtherContent, CertificateLike, CertificateComment, Education
)

# Forms
from .forms import (
    SocialLinkForm, GalleryItemForm, GalleryCommentForm,
    OtherContentForm, AchievementForm, CertificateForm, InternshipForm, AboutFullForm, ProjectForm,
    SkillForm, EducationForm
)

# Excel
from openpyxl import Workbook

# Email
from django.core.mail import send_mail


# -------------------------
# WEBSITE VIEWS
# -------------------------


def about(request):
    about_full = AboutFull.objects.last()
    skills = Skill.objects.all()
    certificates = Certificate.objects.all()
    achievements = Achievement.objects.all()
    internships = Internship.objects.all()
    educations = Education.objects.all()
    other_contents = OtherContent.objects.all()  # 🔥 Add this line

    context = {
        'about': about_full,
        'skills': skills,
        'certificates': certificates,
        'achievements': achievements,
        'internships': internships,
        'educations': educations,
        'other_contents': other_contents,  # 🔥 Send to template
    }
    today = date.today()
    
    # Process certificates for likes and comments
    for cert in certificates:
        cert.is_liked = False
        if request.user.is_authenticated:
            cert.is_liked = CertificateLike.objects.filter(certificate=cert, user=request.user).exists()
        cert.likes_count = CertificateLike.objects.filter(certificate=cert).count()
        cert.comments_list = CertificateComment.objects.filter(certificate=cert).order_by('-created_at')

    context = {
        'about': about_full,
        'skills': skills,
        'certificates': certificates,
        'achievements': achievements,
        'internships': internships,
        'other_contents': other_contents,  # 🔥 Send to template
    }
    return render(request, 'about.html', context)

def projects(request):
    query = request.GET.get('q')
    category = request.GET.get('category')
    projects = Project.objects.all()
    if query:
        projects = projects.filter(title__icontains=query)
    if category:
        projects = projects.filter(category=category)
    return render(request, 'projects.html', {'projects': projects})


def project_details_view(request, id):
    project = get_object_or_404(Project, id=id)
    comments = ProjectComment.objects.filter(project=project).order_by('-created_at')

    if request.method == 'POST' and request.user.is_authenticated:
        comment_text = request.POST.get('comment')
        if comment_text:
            ProjectComment.objects.create(
                project=project,
                user=request.user,
                comment=request.POST['comment']  # ✅ Field name correct
         )

            return redirect('project_details', id=project.id)

    return render(request, 'project_details.html', {
        'project': project,
        'comments': comments
    })


# Public View
def gallery(request):
    query = request.GET.get('q')
    category = request.GET.get('category')
    items = GalleryItem.objects.all()

    if query:
        items = items.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if category:
        items = items.filter(category__icontains=category)
    
    # Randomize order for better masonry layout
    items = items.order_by('?')

    likes = []
    if request.user.is_authenticated:
        likes = GalleryLike.objects.filter(user=request.user).values_list('item_id', flat=True)

    return render(request, 'gallery.html', {
        'items': items,
        'likes': likes,
    })

@login_required
def like_item(request, item_id):
    item = get_object_or_404(GalleryItem, pk=item_id)
    like, created = GalleryLike.objects.get_or_create(user=request.user, item=item)
    if not created:
        like.delete()
    return redirect('gallery')


def contact(request):
    form = MessageForm()
    if request.method == 'POST':
        if request.user.is_authenticated:
            form = MessageForm(request.POST)
            if form.is_valid():
                msg = form.save()

                # Email content
                full_message = f"""
                🔔 New Contact Message from Portfolio

                Name: {msg.name}
                Email: {msg.email}
                Phone: {msg.phone}
                Subject: {msg.subject}

                Message:
                {msg.message}
                """

                send_mail(
                    subject=f"📬 New Contact: {msg.subject}",
                    message=full_message,
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=[settings.EMAIL_HOST_USER],  # your email
                    fail_silently=False,
                )

                messages.success(request, '✅ Message sent successfully!')
                return redirect('contact')
        else:
            messages.warning(request, '⚠️ Please login to send a message.')
            return redirect('login')

    social = SocialLink.objects.all()
    return render(request, 'contact.html', {'form': form, 'social': social})


def register(request):
    if request.method == 'POST':
        # Removed username requirement, using email as username
        password1 = request.POST['password1']
        password2 = request.POST['password2']
        full_name = request.POST['full_name']
        email = request.POST['email']
        gender = request.POST['gender']
        phone = request.POST['phone']
        # Fixed: Profile pic not required

        # Check email (used as username)
        if User.objects.filter(username=email).exists():
            messages.error(request, 'Email already registered!')
            return redirect('register')

        # Password match
        if password1 != password2:
            messages.error(request, 'Passwords do not match!')
            return redirect('register')

        # Name split
        names = full_name.strip().split(' ', 1)
        first_name = names[0]
        last_name = names[1] if len(names) > 1 else ''

        # Create user with email as username
        user = User.objects.create_user(username=email, password=password1, email=email)
        user.first_name = first_name
        user.last_name = last_name
        user.save()

        profile_image = request.FILES.get('profile_image')

        # Update custom profile (automatically created by signals)
        if hasattr(user, 'customprofile'):
            profile = user.customprofile
            profile.gender = gender
            profile.phone = phone
            if profile_image:
                profile.image = profile_image
            profile.save()
        else:
            # Fallback if signal didn't trigger
            CustomProfile.objects.create(
                user=user,
                gender=gender,
                phone=phone,
                image=profile_image if profile_image else 'default-user.png'
            )

        messages.success(request, 'Account created successfully!')
        
        # Check next parameter
        next_url = request.GET.get('next')
        if next_url:
            return redirect(f'/login/?next={next_url}')
            
        return redirect('login')

    return render(request, 'register.html')


# ---------------- Login ----------------
def login_view(request):
    if request.method == 'POST':
        login_input = request.POST['username']  # Can be email or username
        password = request.POST['password']
        
        user = None
        
        # 1. Try to fetch by email first
        try:
            user_obj = User.objects.get(email=login_input)
            # Authenticate using the found user's actual username
            user = authenticate(request, username=user_obj.username, password=password)
        except User.DoesNotExist:
            # 2. If not found by email, try identifying by username directly (only for admins)
            user = authenticate(request, username=login_input, password=password)

        if user:
            # 3. Authorization Check
            if user.is_superuser:
                # Admin can login with either way (handled above)
                login(request, user)
                return redirect('dashboard')
            else:
                # Regular users must login via email (mechanically enforced by registration, 
                # but valid to check if input matches email logic or if they are just blocked from dashboard)
                
                # Verify if they are allowed to login (Requirement: "remaining users need to login through the gmail")
                # Since we register normal users with username=email, logging in with email is standard.
                # If they somehow have a different username, they should use email.
                # If they authenticated via username lookup but input wasn't an email, we could block, 
                # but simpler is to just allow them in but restrict DASHBOARD access.
                
                login(request, user)
                
                # Check for 'next' parameter (e.g., coming from Contact page)
                next_url = request.GET.get('next')
                if next_url:
                    return redirect(next_url)
                return redirect('home')
        else:
            messages.error(request, 'Invalid credentials.')
            return redirect('login')

    return render(request, 'login.html')




# ---------------- Logout ----------------
@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def profile(request):
    profile = CustomProfile.objects.get(user=request.user)
    return render(request, 'profile.html', {'profile': profile})



@login_required
def edit_profile(request):
    user = request.user
    profile = user.customprofile  # Assuming OneToOne link with User

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        gender = request.POST.get('gender')
        phone = request.POST.get('phone')
        profile_img = request.FILES.get('profile_image')

        # Update user basic details
        user.first_name = full_name.split(' ')[0] if ' ' in full_name else full_name
        user.last_name = full_name.split(' ')[1] if ' ' in full_name else ''
        user.email = email
        user.save()

        # Update custom profile
        profile.gender = gender
        profile.phone = phone
        if profile_img:
            profile.image = profile_img
        profile.save()

        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')  # Replace with your profile page name

    return render(request, 'edit_profile.html', {'user': user})



# -------------------------
# DASHBOARD VIEWS
# -------------------------
@login_required
def dashboard(request):
    return render(request, 'dashboard.html')

@login_required
def dashboard_profile(request):
    # Always get or create profile for logged-in user
    profile, created = CustomProfile.objects.get_or_create(user=request.user)

    return render(request, 'profile.html', {
        'profile': profile
    })



from .forms import ProjectForm
from .forms import OtherContentForm
@login_required
def dashboard_projects(request):
    form = ProjectForm()
    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Project added')
            return redirect('dashboard_projects')
    search_query = request.GET.get('search', '')
    if search_query:
        projects = Project.objects.filter(
            Q(title__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    else:
        projects = Project.objects.all()
    # Fixed path: dashboard/projects_crud.html -> dashboard_projects.html
    return render(request, 'dashboard_projects.html', {'form': form, 'projects': projects})

@login_required
def edit_internship(request, pk):
    internship = get_object_or_404(Internship, pk=pk)
    if request.method == 'POST':
        internship.organization = request.POST['organization']
        internship.role = request.POST['role']
        internship.start_date = request.POST['start_date']
        internship.end_date = request.POST.get('end_date') or None
        internship.save()
        return redirect('dashboard_about')
    # Fixed path: dashboard/edit_internship.html -> edit_internship.html
    return render(request, 'edit_internship.html', {'intern': internship})

@login_required
def project_detail_admin(request, pk):
    project = Project.objects.get(pk=pk)
    # Fixed path: project_detail.html -> project_details.html
    return render(request, 'project_details.html', {'project': project})

@login_required
def edit_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == "POST":
        project.title = request.POST.get('title')
        project.category = request.POST.get('category')
        project.description = request.POST.get('description')
        project.live_link = request.POST.get('live_link')
        
        if request.FILES.get('image'):
            project.image = request.FILES.get('image')
        if request.FILES.get('video'):
            project.video = request.FILES.get('video')
        if request.FILES.get('project_file'):
            project.project_file = request.FILES.get('project_file')
            
        project.save()
        messages.success(request, "Project updated successfully.")
        return redirect('dashboard_projects')
        
    return render(request, 'edit_project.html', {'project': project})



# Dashboard View – Upload + List

#     items = GalleryItem.objects.all()
#     form = GalleryItemForm()

#     if request.method == 'POST':
#         form = GalleryItemForm(request.POST, request.FILES)
#         if form.is_valid():
#             form.save()
#             return redirect('dashboard_gallery')

#     return render(request, 'dashboard_gallery.html', {'form': form, 'items': items})


@login_required
def dashboard_gallery(request):
    items = GalleryItem.objects.all()
    form = GalleryItemForm()

    if request.method == 'POST':
        form = GalleryItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            # Auto-detect media type
            fname = item.file.name.lower()
            if fname.endswith(('.mp4', '.mov', '.avi', '.webm')):
                item.media_type = 'video'
            else:
                item.media_type = 'image'
            
            # Default category
            item.category = 'General'
            item.save()
            return redirect('dashboard_gallery')

    context = {
        'items': items,
        'form': form,
    }
    return render(request, 'dashboard_gallery.html', context)

def gallery(request):
    query = request.GET.get('q')
    media_type = request.GET.get('type')
    items = GalleryItem.objects.all()

    if query:
        items = items.filter(Q(title__icontains=query))
    if media_type in ['image', 'video']:
        items = items.filter(media__iendswith=media_type)

    context = {
        'items': items,
    }
    return render(request, 'gallery.html', context)

@login_required
def like_item(request, item_id):
    item = get_object_or_404(GalleryItem, pk=item_id)
    like, created = GalleryLike.objects.get_or_create(user=request.user, item=item)
    if not created:
        like.delete()
    return redirect('gallery')


@login_required
def add_social_link(request):
    if request.method == 'POST':
        SocialLink.objects.create(
            platform=request.POST['platform'],
            icon=request.POST['icon'],
            link=request.POST['link']
        )
    return redirect('dashboard_contact')

@login_required
def edit_social_link(request):
    if request.method == 'POST':
        link = SocialLink.objects.get(id=request.POST['id'])
        link.platform = request.POST['platform']
        link.icon = request.POST['icon']
        link.link = request.POST['link']
        link.save()
    return redirect('dashboard_contact')

@login_required
def delete_social_link(request, pk):
    SocialLink.objects.get(id=pk).delete()
    return redirect('dashboard_contact')

@login_required
def mark_as_read(request, pk):
    msg = get_object_or_404(Message, pk=pk)
    msg.is_read = True
    msg.save()
    messages.success(request, 'Marked as read.')
    return redirect('dashboard_contact')


@login_required
def mark_as_unread(request, pk):
    msg = get_object_or_404(Message, pk=pk)
    msg.is_read = False
    msg.save()
    messages.info(request, 'Marked as unread.')
    return redirect('dashboard_contact')


@login_required
def delete_message(request, pk):
    msg = get_object_or_404(Message, pk=pk)
    msg.delete()
    messages.warning(request, 'Message deleted.')
    return redirect('dashboard_contact')


@login_required
@user_passes_test(lambda u: u.is_superuser)
def dashboard_analysis(request):
    visits_total = SiteVisit.objects.count()
    likes_total = ProjectLike.objects.count()
    comments_total = ProjectComment.objects.count()

    return render(request, 'dashboard_analysis.html', {
        'visits': visits_total,
        'likes': likes_total,
        'comments': comments_total
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def analytics_data(request):
    period = request.GET.get('period', 'daily')

    if period == 'daily':
        data = SiteVisit.objects.extra({'day': "date(sent_at)"}).values('day').annotate(count=Count('id'))
    elif period == 'weekly':
        data = SiteVisit.objects.extra({'week': "strftime('%%W', sent_at)"}).values('week').annotate(count=Count('id'))
    else:
        data = SiteVisit.objects.extra({'month': "strftime('%%m', sent_at)"}).values('month').annotate(count=Count('id'))

    return JsonResponse(list(data), safe=False)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def dashboard_users(request):
    search_query = request.GET.get('search', '')
    if search_query:
        users = User.objects.filter(
            Q(username__icontains=search_query) | 
            Q(email__icontains=search_query)
        )
    else:
        users = User.objects.all()
    return render(request, 'dashboard_users.html', {'users': users})


@login_required
@user_passes_test(lambda u: u.is_superuser)
def dashboard_notifications(request):
    return render(request, 'dashboard_notifications.html')

from django.contrib.auth import logout


def custom_logout_view(request):
    logout(request)
    return redirect('login')



@login_required
def profile_view(request):
    profile, created = CustomProfile.objects.get_or_create(user=request.user)
    return render(request, 'profile.html', {'profile': profile})


from .models import Feedback
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone

@login_required
@user_passes_test(lambda u: u.is_superuser)
def dashboard_testimonials(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        feedback_id = request.POST.get('approve_id')

        try:
            fb = Feedback.objects.get(id=feedback_id)
            if action == 'approve':
                fb.status = 'APPROVED'
                fb.approved_at = timezone.now()
                fb.save()
                messages.success(request, "✅ Testimonial approved!")
            elif action == 'delete':
                fb.delete()
                messages.success(request, "🗑️ Testimonial deleted!")
        except Feedback.DoesNotExist:
            messages.error(request, "⚠️ Testimonial not found.")

        return redirect('dashboard_testimonials')

    # Only show unapproved feedbacks
    feedbacks = Feedback.objects.filter(is_approved=False).order_by('-created_at')
    return render(request, 'dashboard_testimonials.html', {'feedbacks': feedbacks})


@login_required
@user_passes_test(lambda u: u.is_superuser)
def dashboard_users(request):
    search = request.GET.get('search')
    users = User.objects.all().order_by('-date_joined')

    if search:
        users = users.filter(
            Q(username__icontains=search) |
            Q(email__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search)
        )

    return render(request, 'dashboard_users.html', {'users': users})


@login_required
@user_passes_test(lambda u: u.is_superuser)
def delete_user(request, pk):
    user = User.objects.get(id=pk)
    user.delete()
    return redirect('dashboard_users')




@login_required
def export_users_excel(request):
    users = User.objects.all()

    wb = Workbook()
    ws = wb.active
    ws.title = "Users"

    # Headers
    ws.append(['Username', 'Email', 'Full Name', 'Gender', 'Phone', 'Joined On'])

    # Data rows
    for user in users:
        gender = user.customprofile.gender if hasattr(user, 'customprofile') else ''
        phone = user.customprofile.phone if hasattr(user, 'customprofile') else ''
        ws.append([
            user.username,
            user.email,
            user.get_full_name(),
            gender,
            phone,
            user.date_joined.strftime('%d %b %Y'),
        ])

    # Save to memory
    output = BytesIO()
    wb.save(output)
    output.seek(0)

    # Prepare response
    response = HttpResponse(
        output,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename=users_list.xlsx'
    return response



@login_required
def export_contacts_excel(request):
    contact_messages = Message.objects.all().order_by('-sent_at')

    wb = Workbook()
    ws = wb.active
    ws.title = "Contact Messages"

    # Header row
    ws.append(['Name', 'Email', 'Phone', 'Subject', 'Message', 'Received At', 'Status'])

    for msg in contact_messages:
        ws.append([
            msg.name,
            msg.email,
            msg.phone,
            msg.subject,
            msg.message,
            msg.sent_at.strftime("%d-%m-%Y %I:%M %p"),
            "Read" if msg.is_read else "Unread"
        ])

    output = BytesIO()
    wb.save(output)
    output.seek(0)

    response = HttpResponse(
        output,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename=contact_messages.xlsx'
    return response



@login_required
def send_reply(request, msg_id):
    message = get_object_or_404(Message, id=msg_id)

    # Mark as read immediately when user opens this page (View/Reply)
    if not message.is_read:
        message.is_read = True
        message.save()

    if request.method == 'POST':
        subject = request.POST['subject']
        body = request.POST['message']
        to_email = message.email

        send_mail(
            subject,
            body,
            settings.EMAIL_HOST_USER,
            [to_email],
            fail_silently=False,
        )
        
        # Save the reply
        message.reply_content = body
        message.replied_at = timezone.now()
        message.save()

        messages.success(request, "Reply sent successfully! 💌")
        return redirect('dashboard_contact')

    return render(request, 'send_reply.html', {'message': message})

from .forms import HeroSectionForm
from .forms import AboutMiniForm
from .forms import TechnologyForm
from .forms import FeedbackForm
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from .models import HeroSection, AboutMini, Technology, Feedback, SiteSetting
# (Removed Testimonial from import)

def home(request):
    hero = HeroSection.objects.last()
    about = AboutMini.objects.last()
    tools = Technology.objects.all()
    sample_projects = []
    testimonials = Feedback.objects.filter(status='APPROVED').order_by('-approved_at')[:10]

    context = {
        'hero': hero,
        'about': about,
        'tools': tools,
        'sample_projects': sample_projects,
        'testimonials': testimonials,
    }
    return render(request, 'index.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def dashboard_home(request):
    # Auto Cleanup (Rejected > 5 days)
    five_days_ago = timezone.now() - timezone.timedelta(days=5)
    Feedback.objects.filter(status='REJECTED', rejected_at__lt=five_days_ago).delete()

    hero_form = HeroSectionForm()
    about_form = AboutMiniForm()
    tech_form = TechnologyForm()
    site_setting_form = SiteSettingForm()
    
    techs = Technology.objects.all()
    feedbacks = Feedback.objects.all() # Raw list if needed, but we segregate below
    site_setting = SiteSetting.objects.last()
    
    # Context Data
    pending_feedbacks = Feedback.objects.filter(status='PENDING').order_by('-created_at')
    approved_testimonials = Feedback.objects.filter(status='APPROVED').order_by('-approved_at')
    review_history = Feedback.objects.filter(status__in=['REJECTED', 'ARCHIVED']).order_by('-created_at')

    if request.method == 'POST':

        # ✅ Hero Section Update
        if 'hero_submit' in request.POST:
            hero_form = HeroSectionForm(request.POST, request.FILES)
            if hero_form.is_valid():
                HeroSection.objects.all().delete()
                hero_form.save()
                messages.success(request, "Hero section updated!")

        # ✅ About Mini Update
        elif 'about_submit' in request.POST:
            about_form = AboutMiniForm(request.POST, request.FILES)
            if about_form.is_valid():
                AboutMini.objects.all().delete()
                about_form.save()
                return redirect('dashboard_home')
            else:
                print(about_form.errors)



        # ✅ Tech Upload
        elif 'tech_submit' in request.POST:
            tech_form = TechnologyForm(request.POST, request.FILES)
            if tech_form.is_valid():
                tech_form.save()
                messages.success(request, "Technology added!")

        # ✅ Tech Update
        elif 'tech_update' in request.POST:
            tech_id = request.POST.get('tech_id')
            tech = Technology.objects.get(id=tech_id)
            tech.name = request.POST.get('name')
            if request.FILES.get('icon'):
                tech.icon = request.FILES['icon']
            tech.save()
            messages.success(request, "Technology updated!")

        # ✅ Tech Delete
        elif 'tech_delete' in request.POST:
            tech_id = request.POST.get('tech_delete_id')
            Technology.objects.filter(id=tech_id).delete()
            messages.success(request, "Technology deleted!")
        
        # ---------------- FEEDBACK / TESTIMONIAL ACTIONS ----------------

        # ✅ APPROVE Feedback
        elif 'approve_feedback' in request.POST:
            f_id = request.POST.get('feedback_id')
            f = get_object_or_404(Feedback, id=f_id)
            
            # Limit Logic
            current_count = Feedback.objects.filter(status='APPROVED').count()
            if current_count >= 10:
                oldest = Feedback.objects.filter(status='APPROVED').order_by('approved_at').first()
                if oldest:
                    oldest.status = 'ARCHIVED'
                    oldest.save()
            
            f.status = 'APPROVED'
            f.approved_at = timezone.now()
            f.save()
            messages.success(request, "Feedback approved and published!")

        # ✅ REJECT Feedback
        elif 'reject_feedback' in request.POST:
            f_id = request.POST.get('feedback_id')
            f = get_object_or_404(Feedback, id=f_id)
            f.status = 'REJECTED'
            f.rejected_at = timezone.now()
            f.save()
            messages.warning(request, "Feedback rejected.")

        # ✅ RESTORE Feedback (from history)
        elif 'restore_feedback' in request.POST:
            f_id = request.POST.get('feedback_id')
            f = get_object_or_404(Feedback, id=f_id)
            
            # Limit Logic
            current_count = Feedback.objects.filter(status='APPROVED').count()
            if current_count >= 10:
                oldest = Feedback.objects.filter(status='APPROVED').order_by('approved_at').first()
                if oldest:
                    oldest.status = 'ARCHIVED'
                    oldest.save()
            
            f.status = 'APPROVED'
            f.approved_at = timezone.now() # Reset time to now to make it newest? Or keep old? Prompt implies moved back. Let's make it fresh.
            f.save()
            messages.success(request, "Feedback restored to Testimonials!")

        # ✅ DELETE Feedback (Permanent)
        elif 'delete_feedback' in request.POST:
            f_id = request.POST.get('feedback_id')
            Feedback.objects.filter(id=f_id).delete()
            messages.error(request, "Feedback permanently deleted.")

        # ✅ UPDATE Feedback Details
        elif 'update_feedback' in request.POST:
            f_id = request.POST.get('feedback_id')
            f = get_object_or_404(Feedback, id=f_id)
            f.name = request.POST.get('name')
            f.comment = request.POST.get('comment')
            f.rating = request.POST.get('rating')
            if request.FILES.get('profile_image'):
                f.image = request.FILES.get('profile_image')
            f.save()
            messages.success(request, "Feedback updated!")

        # ✅ Add Manual Testimonial (Admin creates directly)
        elif 'manual_testimonial_add' in request.POST:
            try:
                # Limit Check first
                current_count = Feedback.objects.filter(status='APPROVED').count()
                if current_count >= 10:
                    oldest = Feedback.objects.filter(status='APPROVED').order_by('approved_at').first()
                    if oldest:
                        oldest.status = 'ARCHIVED'
                        oldest.save()
                
                Feedback.objects.create(
                    name=request.POST.get('name'),
                    comment=request.POST.get('comment'),
                    rating=request.POST.get('rating'),
                    image=request.FILES.get('profile_image'),
                    status='APPROVED',
                    approved_at=timezone.now()
                )
                messages.success(request, "Testimonial added manually!")
            except Exception as e:
                messages.error(request, f"Error adding testimonial: {e}")

        # ✅ Site settings update
        elif 'logo' in request.FILES or 'theme_mode' in request.POST:
            form = SiteSettingForm(request.POST, request.FILES, instance=site_setting)
            if form.is_valid():
                form.save()
                messages.success(request, "Site setting updated!")

        # ✅ Delete Logo
        elif 'delete_logo' in request.POST:
            if site_setting and site_setting.logo:
                site_setting.logo.delete(save=True)
                messages.success(request, "Logo deleted!")

        # ✅ Delete Hero
        elif 'delete_hero' in request.POST:
            HeroSection.objects.all().delete()
            messages.success(request, "Hero section deleted!")

        # ✅ Delete Mini About
        elif 'delete_about_mini' in request.POST:
            AboutMini.objects.all().delete()
            messages.success(request, "Mini About section deleted!")

        return redirect('dashboard_home')

    hero = HeroSection.objects.last()
    about_mini = AboutMini.objects.last()
    about_full = AboutFull.objects.first() # Fetch AboutFull instance

    context = {
        'pending_feedbacks': pending_feedbacks,
        'approved_testimonials': approved_testimonials,
        'review_history': review_history,
        'hero_form': hero_form,
        'about_form': about_form,
        'tech_form': tech_form,
        'site_setting_form': site_setting_form,
        'techs': techs,
        'feedbacks': feedbacks,
        'site_setting': site_setting,
        'hero': hero,
        'about_mini': about_mini,
        'about_full': about_full, # Pass AboutFull to context
    }

    return render(request, 'dashboard_home.html', context)



from .models import Technology, Feedback
from .forms import TechnologyForm

# TECHNOLOGY CRUD
@login_required
@user_passes_test(lambda u: u.is_superuser)
def technology_list(request):
    techs = Technology.objects.all()
    return render(request, 'dashboard/technology_list.html', {'techs': techs})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def technology_edit(request, pk):
    tech = Technology.objects.get(id=pk)
    if request.method == 'POST':
        form = TechnologyForm(request.POST, request.FILES, instance=tech)
        if form.is_valid():
            form.save()
            messages.success(request, "Technology updated successfully!")
            return redirect('technology_list')
    else:
        form = TechnologyForm(instance=tech)
    return render(request, 'dashboard/technology_edit.html', {'form': form})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def technology_delete(request, pk):
    tech = Technology.objects.get(id=pk)
    tech.delete()
    messages.success(request, "Technology deleted!")
    return redirect('technology_list')


# FEEDBACK CRUD
from django.shortcuts import render, redirect, get_object_or_404
from .models import Feedback
from .forms import FeedbackForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test

# user submit page
def feedback_view(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Feedback submitted!")
            return redirect('feedback')
    else:
        form = FeedbackForm()
    return render(request, 'feedback.html', {'form': form})


# admin view all feedbacks
@login_required
@user_passes_test(lambda u: u.is_superuser)
def feedback_list(request):
    feedbacks = Feedback.objects.all().order_by('-created_at')
    return render(request, 'dashboard/feedback_list.html', {'feedbacks': feedbacks})


@login_required
@user_passes_test(lambda u: u.is_superuser)
def feedback_edit(request, pk):
    feedback = get_object_or_404(Feedback, pk=pk)
    if request.method == 'POST':
        form = FeedbackForm(request.POST, request.FILES, instance=feedback)
        if form.is_valid():
            form.save()
            messages.success(request, "✏️ Feedback updated!")
            return redirect('feedback_list')
    else:
        form = FeedbackForm(instance=feedback)
    return render(request, 'dashboard/feedback_edit.html', {'form': form, 'feedback': feedback})


@login_required
@user_passes_test(lambda u: u.is_superuser)
def feedback_delete(request, pk):
    feedback = get_object_or_404(Feedback, pk=pk)
    feedback.delete()
    messages.success(request, "❌ Feedback deleted!")
    return redirect('feedback_list')


def terms_view(request):
    return render(request, 'terms.html')





from .models import SiteSetting
from .forms import SiteSettingForm

from .models import SiteSetting

@login_required
@user_passes_test(lambda u: u.is_superuser)
def update_site_setting(request):
    setting = SiteSetting.objects.last()

    if request.method == "POST":
        if 'delete_logo' in request.POST:
            if setting and setting.logo:
                setting.logo.delete()
            return redirect('dashboard_home')

        logo = request.FILES.get('logo')
        theme = request.POST.get('theme_mode')

        if not setting:
            setting = SiteSetting()

        if logo:
            setting.logo = logo
        if theme:
            setting.theme_mode = theme

        setting.save()
        messages.success(request, "Site Settings Updated")
        return redirect('dashboard_home')




# ---------------- MISSING VIEWS ----------------

@login_required
@user_passes_test(lambda u: u.is_superuser)
def add_other_content(request):
    if request.method == 'POST':
        form = OtherContentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Added successfully.")
            return redirect('dashboard_about')
    else:
        form = OtherContentForm()
    return render(request, 'add_other_content.html', {'form': form})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def edit_other_content(request, id):
    content = get_object_or_404(OtherContent, id=id)
    if request.method == 'POST':
        form = OtherContentForm(request.POST, request.FILES, instance=content)
        if form.is_valid():
            form.save()
            messages.success(request, "Updated successfully.")
            return redirect('dashboard_about')
    else:
        form = OtherContentForm(instance=content)
    return render(request, 'edit_other_content.html', {'form': form})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def delete_other_content(request, id):
    get_object_or_404(OtherContent, id=id).delete()
    return redirect('dashboard_about')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def add_skill(request):
    if request.method == 'POST':
        Skill.objects.create(
            name=request.POST['name'], 
            percentage=request.POST['percentage'],
            category=request.POST.get('category', 'Technical')
        )
    return redirect('dashboard_about')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def edit_skill(request, id):
    skill = get_object_or_404(Skill, id=id)
    if request.method == 'POST':
        skill.name = request.POST['name']
        skill.percentage = request.POST['percentage']
        skill.category = request.POST.get('category', 'Technical')
        skill.save()
    return redirect('dashboard_about')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def delete_skill(request, skill_id):
    get_object_or_404(Skill, id=skill_id).delete()
    return redirect('dashboard_about')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def upload_certificate(request):
    if request.method == 'POST':
        form = CertificateForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
    return redirect('dashboard_about')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def edit_certificate(request, id):
    cert = get_object_or_404(Certificate, id=id)
    if request.method == 'POST':
        form = CertificateForm(request.POST, request.FILES, instance=cert)
        if form.is_valid():
            form.save()
    return redirect('dashboard_about')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def delete_certificate(request, id):
    get_object_or_404(Certificate, id=id).delete()
    return redirect('dashboard_about')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def add_internship(request):
    if request.method == 'POST':
        form = InternshipForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
    return redirect('dashboard_about')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def delete_internship(request, pk):
    get_object_or_404(Internship, pk=pk).delete()
    return redirect('dashboard_about')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def add_achievement(request):
    if request.method == 'POST':
        try:
            form = AchievementForm(request.POST) 
            if form.is_valid():
                form.save()
        except NameError:
             Achievement.objects.create(title=request.POST.get('title'), description=request.POST.get('description'))
    return redirect('dashboard_about')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def upload_project(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Project uploaded!")
    return redirect('dashboard_projects')

# ---------------- DASHBOARD (Admin Only) ----------------

@user_passes_test(lambda u: u.is_superuser)
def dashboard(request):
    # Quick Stats
    visit_count = SiteVisit.objects.count()
    project_count = Project.objects.count()
    msg_count = Message.objects.count()

    # Visitor Graph (Last 7 days)
    today = date.today()
    dates = []
    counts = []
    for i in range(6, -1, -1):
        d = today   # Logic for date subtraction simple version
        # For real implementation use datetime delta
        # Keeping it simple for overview
        pass

    context = {
        'visit_count': visit_count,
        'project_count': project_count,
        'msg_count': msg_count,
    }
    return render(request, 'dashboard.html', context)

@user_passes_test(lambda u: u.is_superuser)
def dashboard_projects(request):
    projects = Project.objects.all().order_by('-created_at')
    form = ProjectForm()
    
    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Project added!')
            return redirect('dashboard_projects')
            
    return render(request, 'dashboard_projects.html', {'projects': projects, 'form': form})

@user_passes_test(lambda u: u.is_superuser)
def edit_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Project updated!')
            return redirect('dashboard_projects')
    else:
        form = ProjectForm(instance=project)
    return render(request, 'edit_project.html', {'form': form, 'project': project})

@user_passes_test(lambda u: u.is_superuser)
def delete_project(request, pk):
    get_object_or_404(Project, pk=pk).delete()
    messages.success(request, 'Project deleted!')
    return redirect('dashboard_projects')

@user_passes_test(lambda u: u.is_superuser)
def dashboard_about(request):
    about = AboutFull.objects.first()
    skills = Skill.objects.all()
    certificates = Certificate.objects.all()
    internships = Internship.objects.all()
    # Handle missing models gracefully if migrations not run, but we added them
    try:
        achievements = Achievement.objects.all()
    except:
        achievements = []
    
    try:
        other_contents = OtherContent.objects.all()
    except:
        other_contents = []

    # Initialize forms
    about_form = AboutFullForm(instance=about) if about else AboutFullForm()
    
    context = {
        'about': about,
        'skills': skills,
        'certificates': certificates,
        'internships': internships,
        'achievements': achievements,
        'other_contents': other_contents,
        'about_form': about_form,
        'skill_form': SkillForm(),
        'certificate_form': CertificateForm(),
        'internship_form': InternshipForm(),
        # Check if AchievementForm is available
        'achievement_form': AchievementForm() if 'AchievementForm' in globals() else None,
        'other_content_form': OtherContentForm() if 'OtherContentForm' in globals() else None,
    }
    return render(request, 'dashboard_about.html', context)

@user_passes_test(lambda u: u.is_superuser)
def dashboard_users(request):
    users = User.objects.all()
    search = request.GET.get('search')
    if search:
        users = users.filter(Q(username__icontains=search) | Q(email__icontains=search))
    return render(request, 'dashboard_users.html', {'users': users})

@user_passes_test(lambda u: u.is_superuser)
def delete_user(request, pk):
    if request.user.id == pk:
        messages.error(request, "You cannot delete yourself.")
    else:
        u = get_object_or_404(User, id=pk)
        u.delete()
        messages.success(request, "User deleted.")
    return redirect('dashboard_users')



@user_passes_test(lambda u: u.is_superuser)
def dashboard_gallery(request):
    items = GalleryItem.objects.all()
    form = GalleryItemForm()
    
    if request.method == 'POST':
        form = GalleryItemForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Item uploaded!")
            return redirect('dashboard_gallery')

    return render(request, 'dashboard_gallery.html', {'items': items, 'form': form})

@login_required
def like_project(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    like, created = ProjectLike.objects.get_or_create(project=project, user=request.user)
    if not created:
        like.delete()
    return redirect('project_details', id=project_id)

@user_passes_test(lambda u: u.is_superuser)
def edit_item(request, pk):
    item = get_object_or_404(GalleryItem, pk=pk)
    if request.method == 'POST':
        form = GalleryItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            return redirect('dashboard_gallery')
    else:
        form = GalleryItemForm(instance=item)
    return render(request, 'edit_item.html', {'form': form})

@user_passes_test(lambda u: u.is_superuser)
def delete_item(request, pk):
    get_object_or_404(GalleryItem, pk=pk).delete()
    return redirect('dashboard_gallery')

@user_passes_test(lambda u: u.is_superuser)
def update_about_full(request):
    if request.method == 'POST':
        about = AboutFull.objects.first()
        if not about:
            about = AboutFull()
        form = AboutFullForm(request.POST, request.FILES, instance=about)
        if form.is_valid():
            obj = form.save(commit=False)
            if 'delete_background_image' in request.POST:
                obj.background_image.delete(save=False)
                obj.background_image = None
            obj.save()
            messages.success(request, "Main Profile updated successfully!")
        else:
            messages.error(request, "Error updating profile. Please check the form.")
    return redirect('dashboard_about')

@user_passes_test(lambda u: u.is_superuser)
def delete_about_full(request):
    if request.method == 'POST':
        AboutFull.objects.all().delete()
        messages.success(request, "Main Profile deleted!")
    return redirect('dashboard_about')

@user_passes_test(lambda u: u.is_superuser)
def dashboard_contact(request):
    messages_list = Message.objects.all().order_by('-sent_at')
    links = SocialLink.objects.all()
    
    social_form = SocialLinkForm()
    
    if request.method == 'POST':
        # Handle Social Link Addition
        social_form = SocialLinkForm(request.POST, request.FILES)
        if social_form.is_valid():
            social_form.save()
            messages.success(request, "Link added!")
            return redirect('dashboard_contact')
            
    return render(request, 'dashboard_contact.html', {
        'contact_messages': messages_list,
        'links': links,
        'form': social_form
    })

@user_passes_test(lambda u: u.is_superuser)
def manage_education(request):
    if request.method == 'POST':
        # Delete
        if 'delete_id' in request.POST:
            edu_id = request.POST.get('delete_id')
            education = get_object_or_404(Education, id=edu_id)
            education.delete()
            messages.success(request, "Education deleted successfully!")
            return redirect('dashboard_about')
            
        # Add/Edit
        edu_id = request.POST.get('edu_id')
        if edu_id:
            education = get_object_or_404(Education, id=edu_id)
            form = EducationForm(request.POST, instance=education)
            action = "updated"
        else:
            form = EducationForm(request.POST)
            action = "added"
            
        if form.is_valid():
            form.save()
            messages.success(request, f"Education {action} successfully!")
        else:
            messages.error(request, "Error saving education details.")
    
    return redirect('dashboard_about')

@user_passes_test(lambda u: u.is_superuser)
def manage_other_content(request):
    if request.method == 'POST':
        if 'delete_id' in request.POST:
             oid = request.POST.get('delete_id')
             OtherContent.objects.get(id=oid).delete()
             messages.success(request, "Item deleted!")
             return redirect('dashboard_about')
        
        oid = request.POST.get('oid')
        if oid:
            obj = get_object_or_404(OtherContent, id=oid)
            form = OtherContentForm(request.POST, request.FILES, instance=obj)
        else:
            form = OtherContentForm(request.POST, request.FILES)
        
        if form.is_valid():
            form.save()
            messages.success(request, "Saved successfully!")
        else:
            messages.error(request, "Error saving.")
            
    return redirect('dashboard_about')

@login_required
def like_certificate(request, id):
    cert = get_object_or_404(Certificate, id=id)
    like, created = CertificateLike.objects.get_or_create(certificate=cert, user=request.user)
    if not created:
        like.delete()
    return redirect('/about/#cert-' + str(id))

@login_required
def comment_certificate(request, id):
    cert = get_object_or_404(Certificate, id=id)
    if request.method == 'POST':
        comment = request.POST.get('comment')
        if comment:
            CertificateComment.objects.create(certificate=cert, user=request.user, comment=comment)
    return redirect('/about/#cert-' + str(id))
@login_required
def delete_certificate_comment(request, id):
    comment = get_object_or_404(CertificateComment, id=id)
    cert_id = comment.certificate.id
    if request.user == comment.user or request.user.is_superuser:
        comment.delete()
    return redirect('/about/#cert-' + str(cert_id))

@login_required
def edit_certificate_comment(request, id):
    comment = get_object_or_404(CertificateComment, id=id)
    cert_id = comment.certificate.id
    if request.user == comment.user or request.user.is_superuser:
        if request.method == 'POST':
            new_text = request.POST.get('comment')
            if new_text:
                comment.comment = new_text
                comment.save()
    return redirect('/about/#cert-' + str(cert_id))

@login_required
@user_passes_test(lambda u: u.is_superuser)
def bulk_delete_messages(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'delete_all':
            count = Message.objects.count()
            Message.objects.all().delete()
            messages.success(request, f"All {count} messages deleted successfully!")
            
        elif action == 'delete_selected':
            selected_ids = request.POST.getlist('selected_ids')
            if selected_ids:
                count = Message.objects.filter(id__in=selected_ids).delete()[0]
                messages.success(request, f"{count} selected messages deleted successfully!")
            else:
                messages.warning(request, "No messages selected!")
                
    return redirect('dashboard_contact')
