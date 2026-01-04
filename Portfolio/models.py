from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
import mimetypes

# 1. Logo & Theme
class SiteSetting(models.Model):
    logo = models.ImageField(upload_to='logo/')
    theme_mode = models.CharField(max_length=10, choices=[('light', 'Light'), ('dark', 'Dark')], default='light')

# 2. Home Hero Section
class HeroSection(models.Model):
    hero_image = models.ImageField(upload_to='home/')
    title = models.CharField(max_length=200)
    name = models.CharField(max_length=100)
    resume = models.FileField(upload_to='resume/')
    explore_text = models.CharField(max_length=100, default='Explore More')

# 3. About Section
class AboutMini(models.Model):
    about_text = models.TextField()
    image = models.ImageField(upload_to='about/')
    satisfied_clients = models.IntegerField(default=0)
    done_projects = models.IntegerField(default=0)

class AboutFull(models.Model):
    background_image = models.ImageField(upload_to='about/', null=True, blank=True)
    description = models.TextField()
    image = models.ImageField(upload_to='about/')

# 4. Skills
class Skill(models.Model):
    CATEGORY_CHOICES = [
        ('Technical', 'Technical'),
        ('Professional', 'Professional')
    ]
    name = models.CharField(max_length=100)
    percentage = models.IntegerField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='Technical')

# 5. Certificates
class Certificate(models.Model):
    title = models.CharField(max_length=200)
    tech_used = models.CharField(max_length=300)
    file = models.FileField(upload_to='certificates/')

    

    def __str__(self):
        return self.title

class CertificateLike(models.Model):
    certificate = models.ForeignKey(Certificate, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

class CertificateComment(models.Model):
    certificate = models.ForeignKey(Certificate, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

# 6. Achievements
class Achievement(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()

# 7. Internship
class Internship(models.Model):
    organization = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    still_continuing = models.BooleanField(default=False)
    proof = models.FileField(upload_to='internship_proofs/', null=True, blank=True)

    def title(self):
        return f"{self.organization} - {self.role}"

# 8. Technology Scroller
class Technology(models.Model):
    name = models.CharField(max_length=100)
    icon = models.ImageField(upload_to='technologies/')


class Education(models.Model):
    institution = models.CharField(max_length=200)
    degree = models.CharField(max_length=200)
    duration = models.CharField(max_length=50, help_text="e.g. 2020 - 2024")
    score = models.CharField(max_length=50, blank=True, null=True, help_text="e.g. 8.5 CGPA")
    
    def __str__(self):
        return f"{self.degree} at {self.institution}"



# 9. Projects
class Project(models.Model):
    CATEGORY_CHOICES = [
        ('video', 'Video'),
        ('image', 'Image'),
        ('3d', '3D Model'),
        ('website', 'Website'),
    ]
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    image = models.ImageField(upload_to='projects/')
    video = models.FileField(upload_to='projects/videos/', null=True, blank=True)
    description = models.TextField()
    project_file = models.FileField(upload_to='projects/files/', null=True, blank=True)
    live_link = models.URLField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class ProjectComment(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class ProjectLike(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

# 10. Gallery
class GalleryItem(models.Model):
    MEDIA_CHOICES = (
        ('image', 'Image'),
        ('video', 'Video'),
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    media_type = models.CharField(max_length=10, choices=MEDIA_CHOICES)
    file = models.FileField(upload_to='gallery/')
    category = models.CharField(max_length=100)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class GalleryLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    item = models.ForeignKey(GalleryItem, on_delete=models.CASCADE)
    liked_at = models.DateTimeField(auto_now_add=True)

class GalleryComment(models.Model):
    item = models.ForeignKey(GalleryItem, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    comment = models.TextField()
    commented_at = models.DateTimeField(auto_now_add=True)

# 11. Messages
from django.db import models

class Message(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    reply_content = models.TextField(blank=True, null=True)
    replied_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} - {self.subject}"




class SocialLink(models.Model):
    platform = models.CharField(max_length=100)
    url = models.URLField()
    icon = models.ImageField(upload_to='social_icons/', null=True, blank=True)  # 🆕

    def __str__(self):
        return self.platform



# 12. Feedback
# 12. Feedback
class Feedback(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('ARCHIVED', 'Archived'),
    ]
    name = models.CharField(max_length=100)
    comment = models.TextField()
    rating = models.IntegerField()
    image = models.ImageField(upload_to='feedback/', blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} - {self.status}"



# 14. Site Visitors
class SiteVisit(models.Model):
    date = models.DateField(auto_now_add=True)
    ip_address = models.GenericIPAddressField()
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)



# 16. Custom Profile (Only ONE model)
class CustomProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    gender = models.CharField(max_length=10)
    image = models.ImageField(upload_to='profile_images/', default='default-user.png')  # ✅ This line must be there


# models.py
class OtherContent(models.Model):
    title = models.CharField(max_length=200, blank=True, null=True)
    subtitle = models.CharField(max_length=200, blank=True, null=True)
    content = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='others/images/', blank=True, null=True)
    file = models.FileField(upload_to='others/files/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    DISPLAY_CHOICES = [
        ('paragraph', 'Paragraph'),
        ('table', 'Table'),
    ]
    display_type = models.CharField(max_length=20, choices=DISPLAY_CHOICES, default='paragraph')
    table_columns = models.CharField(max_length=500, blank=True, null=True, help_text="Comma separated column names (e.g. Year, Role, Company)")

    def __str__(self):
        return self.title or "Other Content"
        
    @property
    def get_columns(self):
        if self.table_columns:
            return [x.strip() for x in self.table_columns.split(',')]
        return []

    @property
    def get_rows(self):
        if self.content:
            rows = []
            # Split by newline for rows
            lines = self.content.replace('\r\n', '\n').split('\n')
            for line in lines:
                 if line.strip():
                     # Split by comma for columns
                     rows.append([x.strip() for x in line.split(',')])
            return rows
        return []
