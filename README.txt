PROJECT OVERVIEW: DYNAMIC PORTFOLIO MANAGEMENT SYSTEM
=====================================================

This project is a comprehensive, dynamic Data Science / Developer Portfolio web application built with Django. It features a public-facing portfolio interface and a robust administrative dashboard for managing all content without coding.

TECHNOLOGY STACK
----------------
1.  **Backend:**
    *   **Logic:** Python 3.x
    *   **Framework:** Django 3.2.25
        *   Used for MVT architecture, ORM, Form handling, Authentication, and Routing.
    *   **Database:** SQLite (Default) - Can be easily switched to PostgreSQL/MySQL.

2.  **Frontend:**
    *   **Structure:** HTML5 (Django Templates / Jinja2).
    *   **Styling:** 
        *   **Custom CSS Variables:** Implements Google's Material Design 3 (Material You) color system with dynamic Dark/Light mode support.
        *   **Responsiveness:** Grid and Flexbox layouts for mobile-friendly design.
    *   **Icons:** Material Icons Outlined (Google Fonts).
    *   **Interactivity:** Vanilla JavaScript (ES6+) used for:
        *   Modal management (Popups).
        *   Theme switching (Dark/Light mode with LocalStorage persistence).
        *   Previewing uploaded files.
        *   Expand/Collapse sections.
        *   Sidebar navigation toggling.

3.  **Key Libraries & Modules:**
    *   **Pillow:** Image processing (handling user uploads).
    *   **openpyxl:** Data export (Exporting registered users to Excel).
    *   **django-crispy-forms** (implied or manual form styling): Utilized standard Django ModelForms.

FEATURES
--------

### 1. Public Portfolio (Frontend)
The public interface is designed to showcase professional achievements with a modern, high-contrast aesthetic.
*   **Home Page:** Dynamic intro text, profile image, scrolling marquee, and downloadable Resume/CV.
*   **About Page:**
    *   **Profile Section:** Detailed bio and banner image.
    *   **Skills:** Categorized as "Technical" and "Professional" with visual progress bars.
    *   **Education:** Displayed in a responsive table.
    *   **Certificates:** Grid view with PDF preview/download, Like button, and Comment system.
    *   **Internships:** Timeline view with "View Proof" links.
    *   **More Details:** Flexible content area supporting both Paragraphs (with pre-formatted text) and Tables.
*   **Projects Page:** Showcase of projects with titles, descriptions, images, technologies used, and GitHub/Live links. Filterable by search.
*   **Gallery:** A collection of images/photos.
*   **Contact Page:** A functional contact form that saves messages to the database and sends an email notification (SMTP configured).

### 2. User Authentication & Profile
*   **Registration/Login:** Secure user account creation.
*   **Profile Management:** Users can update their Profile Picture, Phone Number, and Gender.
*   **Dark/Light Mode:** Global theme switcher with persistent preference.

### 3. Admin Dashboard (CMS)
A protected area (Superuser only) to manage the entire website's content dynamically.
*   **Overview:** Stats and quick links.
*   **Site Settings:** Edit the Home page text and Resume file.
*   **Manage About:**
    *   **Skills:** Add/Edit/Delete skills and assign percentages.
    *   **Education:** Add/Edit/Delete education history.
    *   **Certificates:** Upload certificates (PDF/Images) and manage comments.
    *   **Internships:** Manage work experience entries.
    *   **More Details (Other Content):** A flexible builder to add custom sections in either "Table" or "Paragraph" format with file attachments.
*   **Manage Projects:** CRUD operations for portfolio projects.
*   **Manage Gallery:** Upload and delete images.
*   **Manage Users:** 
    *   View all registered users in a searchable table.
    *   Filter by Username or Email.
    *   **Export to Excel** functionality.
    *   Delete users.
*   **Messages:** Read inquiries sent via the Contact form.

SETUP & INSTALLATION
--------------------
1.  **Prerequisites:** Python installed.
2.  **Install Requirements:**
    `pip install django pillow openpyxl`
3.  **Run Migrations:**
    `python manage.py makemigrations`
    `python manage.py migrate`
4.  **Create Admin User:**
    `python manage.py createsuperuser`
5.  **Run Server:**
    `python manage.py runserver`
6.  **Access:**
    *   Website: `http://127.0.0.1:8000/`
    *   Dashboard: `http://127.0.0.1:8000/dashboard/` (Requires Superuser login)

CONFIGURATION
-------------
*   **Email Settings:** Configured in `settings.py` using Gmail SMTP. Ensure "Less Secure Apps" or App Password is used for the sender email.
*   **Static/Media:** Configured to serve static assets and user-uploaded media files.

PROJECT STRUCTURE
-----------------
*   `MyProject/`: Project configuration (settings, urls).
*   `Portfolio/`: Main application.
    *   `models.py`: Database schema (About, Project, Skill, Certificate, etc.).
    *   `views.py`: Application logic and view controllers.
    *   `urls.py`: URL routing.
    *   `templates/`: HTML files (dashboard_*.html, about.html, etc.).
    *   `static/`: CSS, Images, JS.
