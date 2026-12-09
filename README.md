# Online Examination System

A simple Online Examination System built with **Django**, **Django REST Framework**, **Django Templates**, **Bootstrap**, **JavaScript**, and **PostgreSQL**.

## Features

- **Student**
  - Register and log in
  - View available exams within the active schedule
  - Start an exam and navigate between questions
  - View a live countdown timer and auto-save answers
  - Submit an exam and view results and past attempts
- **Teacher**
  - Create, edit, publish, and unpublish exams
  - Add multiple-choice questions and options
  - Set duration, schedule window, marks, and negative marking
  - View student attempts and scores
- **Admin**
  - Manage students and teachers
  - Activate or deactivate user accounts
  - Add subjects and view all exams

## Tech Stack

- **Backend:** Python, Django, Django REST Framework
- **Frontend:** Django Templates, Bootstrap 5, JavaScript
- **Database:** PostgreSQL
- **Authentication:** Django Session Auth (templates) + Simple JWT (APIs)

## Project Structure

```text
online_exam_system/
├── exam_system/          # Project settings and URL routing
├── apps/
│   ├── accounts/    # Custom user model, roles, login/register, admin panel
│   ├── exams/       # Exams, subjects, dashboards, available exam API
│   ├── questions/   # Questions and MCQ choices
│   ├── attempts/    # Exam attempts, timer check, auto-save API, grading
│   └── results/     # Attempt history and result views
├── templates/       # HTML templates using Bootstrap 5
├── static/          # CSS and JavaScript (timer & auto-save)
├── manage.py
└── requirements.txt
