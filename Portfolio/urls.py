from django.urls import path
from . import views
from django.contrib.auth import views as auth_views


urlpatterns = [
    # Public pages
    path('dashboard/others/add/', views.add_other_content, name='add_other_content'),
    path('dashboard/others/delete/<int:id>/', views.delete_other_content, name='delete_other_content'),

    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('projects/', views.projects, name='projects'),
    path('gallery/', views.gallery, name='gallery'),
    path('gallery/like/<int:item_id>/', views.like_item, name='like_item'),
    path('contact/', views.contact, name='contact'),
    path('export-users/', views.export_users_excel, name='export_users_excel'),
    path('dashboard/contact/export/', views.export_contacts_excel, name='export_contacts_excel'),

    # Auth
    path('login/', views.login_view, name='login'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('edit/', views.edit_profile, name='edit_profile'),
    path('contact/reply/<int:msg_id>/', views.send_reply, name='send_reply'),

    # Dashboard base

    # urls.py
    path('projects/<int:id>/', views.project_details_view, name='project_details'),

    # Dashboard sections
    path('dashboard/', views.dashboard, name='dashboard'),  # ✅ your custom dashboard view
    path('dashboard/profile/', views.dashboard_profile, name='dashboard_profile'),


    # Technology CRUD
    path('dashboard/technologies/', views.technology_list, name='technology_list'),
    path('dashboard/technologies/edit/<int:pk>/', views.technology_edit, name='technology_edit'),
    path('dashboard/technologies/delete/<int:pk>/', views.technology_delete, name='technology_delete'),
    # urls.py
    path('dashboard/about/edit-skill/<int:id>/', views.edit_skill, name='edit_skill'),
    path('dashboard/about/delete-skill/<int:skill_id>/', views.delete_skill, name='delete_skill'),


   
    path('dashboard/about/edit-other/<int:id>/', views.edit_other_content, name='edit_other_content'),


    path('dashboard/about/', views.dashboard_about, name='dashboard_about'),
    path('dashboard/projects/', views.dashboard_projects, name='dashboard_projects'),
    
    path('dashboard/contact/', views.dashboard_contact, name='dashboard_contact'),
    path('manage-education/', views.manage_education, name='manage_education'),
    path('manage-other-content/', views.manage_other_content, name='manage_other_content'),
    path('dashboard/message/read/<int:pk>/', views.mark_as_read, name='mark_as_read'),
    path('dashboard/message/unread/<int:pk>/', views.mark_as_unread, name='mark_as_unread'),
    path('dashboard/message/delete/<int:pk>/', views.delete_message, name='delete_message'),
    path('dashboard/messages/bulk-delete/', views.bulk_delete_messages, name='bulk_delete_messages'),
    
    path('dashboard/analytics/', views.dashboard_analysis, name='dashboard_analysis'),
    path('dashboard/analytics/data/', views.analytics_data, name='analytics_data'),
    path('dashboard/users/', views.dashboard_users, name='dashboard_users'),
    path('dashboard/notifications/', views.dashboard_notifications, name='dashboard_notifications'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('dashboard/about/add-internship/', views.add_internship, name='add_internship'),
    path('dashboard/about/edit-internship/<int:pk>/', views.edit_internship, name='edit_internship'),
    path('dashboard/about/delete-internship/<int:pk>/', views.delete_internship, name='delete_internship'),

# CRUD operations in about
    path('dashboard/about/update/', views.update_about_full, name='update_about_full'),
    path('dashboard/about/delete/', views.delete_about_full, name='delete_about_full'),
    path('dashboard/about/add-skill/', views.add_skill, name='add_skill'),
    path('upload-certificate/', views.upload_certificate, name='upload_certificate'),
    path('edit-certificate/<int:id>/', views.edit_certificate, name='edit_certificate'),
    path('delete-certificate/<int:id>/', views.delete_certificate, name='delete_certificate'),
    path('about/certificate/like/<int:id>/', views.like_certificate, name='like_certificate'),
    path('about/certificate/comment/<int:id>/', views.comment_certificate, name='comment_certificate'),
    path('about/certificate/comment/delete/<int:id>/', views.delete_certificate_comment, name='delete_certificate_comment'),
    path('about/certificate/comment/edit/<int:id>/', views.edit_certificate_comment, name='edit_certificate_comment'),

    path('dashboard/about/add-achievement/', views.add_achievement, name='add_achievement'),
    # CRUD operations in projects
    path('dashboard/projects/upload/', views.upload_project, name='upload_project'),
    path('dashboard/projects/<int:pk>/delete/', views.delete_project, name='delete_project'),
    path('dashboard/projects/<int:pk>/edit/', views.edit_project, name='edit_project'),
    path('dashboard/projects/<int:pk>/view/', views.project_detail_admin, name='project_detail_admin'),

    path('like/<int:project_id>/', views.like_project, name='like_project'),

    path('dashboard/testimonials/', views.dashboard_testimonials, name='dashboard_testimonials'),
    path('dashboard/users/', views.dashboard_users, name='dashboard_users'),
    path('dashboard/users/delete/<int:pk>/', views.delete_user, name='delete_user'),

    path('dashboard/gallery/', views.dashboard_gallery, name='dashboard_gallery'),
    path('dashboard/gallery/edit/<int:pk>/', views.edit_item, name='edit_item'),
    path('dashboard/gallery/delete/<int:pk>/', views.delete_item, name='delete_item'),
    path('terms/', views.terms_view, name='terms'),
    
    path('dashboard/home/', views.dashboard_home, name='dashboard_home'),
    path('dashboard/site-setting/', views.update_site_setting, name='update_site_setting'),
    
    path('feedback/', views.feedback_view, name='feedback'),
    path('dashboard/feedbacks/', views.feedback_list, name='feedback_list'),
    path('dashboard/feedbacks/<int:pk>/edit/', views.feedback_edit, name='feedback_edit'),
    path('dashboard/feedbacks/<int:pk>/delete/', views.feedback_delete, name='feedback_delete'),
]

