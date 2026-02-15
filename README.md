# Agya Mishra — Personal Portfolio Website

A complete, functional personal portfolio website built with **Python Flask**, **SQLite**, and **Bootstrap 5**.

## 🚀 Features

- **Public Pages**:
  - **Home**: Dynamic hero section and feature highlights.
  - **About**: Professional bio and skills overview.
  - **Portfolio**: Grid display of projects with a title-based search bar.
  - **Contact**: Functional form for visitors to send messages.
- **Admin System**:
  - Secure Admin Registration and Login/Logout.
  - Protected Dashboard showing message statistics.
  - Full CRUD (Create, Read, Update, Delete) for portfolio projects.
  - Flash message notifications for all form operations.

## 🛠️ Tech Stack

- **Backend**: Python Flask, Flask-SQLAlchemy, Flask-Login
- **Frontend**: HTML5, CSS3, Bootstrap 5 (CDN), JavaScript
- **Database**: SQLite

## 📁 Project Structure

```text
.
├── app.py              # Main Flask application & Database models
├── requirements.txt    # Python dependencies
├── portfolio.db        # SQLite database file (auto-generated)
├── static/
│   ├── css/style.css   # Custom modern styles
│   └── uploads/        # Directory for project image uploads
└── templates/          # Jinja2 HTML templates
    ├── base.html       # Master layout with Navbar & Footer
    ├── home.html       # Landing page
    ├── about.html      # Bio and Skills
    ├── portfolio.html  # Project display with Search
    ├── contact.html    # Contact form page
    ├── login.html      # Admin Login
    ├── register.html   # Admin Registration
    ├── dashboard.html  # Admin Panel (Projects & Messages)
    └── project_form.html # Add/Edit Project form
```

## 🚥 Database Schema

- **User**: `id`, `username`, `password_hash`, `bio`
- **Project**: `id`, `title`, `description`, `image_filename`, `link`, `user_id` (FK)
- **Message**: `id`, `sender_name`, `email`, `content`, `date_sent`

## 🏁 Getting Started

### Prerequisites
- Python 3.8+

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd web-technology
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Access the site**:
   Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

## 🔑 Admin Access

1. Go to `/register` to create your admin account.
2. Go to `/login` to access the dashboard.
3. Manage projects and view messages at `/dashboard`.

---
*Created for University Assignment by Agya Mishra*
