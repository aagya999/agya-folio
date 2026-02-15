# =============================================================================
# app.py — Personal Portfolio Website
# Backend: Flask, Flask-SQLAlchemy, Flask-Login
# Database: SQLite
# =============================================================================

import os
from datetime import datetime

from flask import (
    Flask, render_template, redirect, url_for,
    request, flash, abort
)
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager, UserMixin, login_user,
    logout_user, login_required, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

# =============================================================================
# 1. APP CONFIGURATION
# =============================================================================

app = Flask(__name__)
app.config['SECRET_KEY'] = 'super-secret-key-change-in-production'

# ------ Database ------
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = \
    'sqlite:///' + os.path.join(basedir, 'portfolio.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# ------ File Uploads ------
UPLOAD_FOLDER = os.path.join(basedir, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 4 * 1024 * 1024  # 4 MB limit

# Create uploads directory if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ------ Extensions ------
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'           # Redirect here when @login_required fails
login_manager.login_message_category = 'warning'

# =============================================================================
# 2. DATABASE MODELS (3 Tables)
# =============================================================================

class User(UserMixin, db.Model):
    """Admin user model — stores credentials and bio."""
    __tablename__ = 'user'

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    bio           = db.Column(db.Text, default='')

    # One-to-Many relationship: one User → many Projects
    projects = db.relationship('Project', backref='author', lazy=True,
                               cascade='all, delete-orphan')

    def set_password(self, password):
        """Hash and store the password."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verify a password against the stored hash."""
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class Project(db.Model):
    """Portfolio project — linked to a User via user_id FK."""
    __tablename__ = 'project'

    id             = db.Column(db.Integer, primary_key=True)
    title          = db.Column(db.String(200), nullable=False)
    description    = db.Column(db.Text, nullable=False)
    image_filename = db.Column(db.String(300), default='')
    link           = db.Column(db.String(500), default='')
    user_id        = db.Column(db.Integer, db.ForeignKey('user.id'),
                               nullable=False)

    def __repr__(self):
        return f'<Project {self.title}>'


class Message(db.Model):
    """Contact-form message from a visitor."""
    __tablename__ = 'message'

    id          = db.Column(db.Integer, primary_key=True)
    sender_name = db.Column(db.String(120), nullable=False)
    email       = db.Column(db.String(120), nullable=False)
    content     = db.Column(db.Text, nullable=False)
    date_sent   = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Message from {self.sender_name}>'


# Flask-Login loader callback
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# =============================================================================
# 3. HELPER FUNCTIONS
# =============================================================================

def allowed_file(filename):
    """Return True if the file extension is in the allowed set."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# =============================================================================
# 4. PUBLIC ROUTES
# =============================================================================

@app.route('/')
def home():
    """Landing / Home page."""
    return render_template('home.html')


@app.route('/about')
def about():
    """About page — shows the first admin's bio."""
    admin = User.query.first()
    return render_template('about.html', admin=admin)


@app.route('/portfolio')
def portfolio():
    """Portfolio page with optional search by project title."""
    query = request.args.get('q', '').strip()
    if query:
        # Case-insensitive search using LIKE
        projects = Project.query.filter(
            Project.title.ilike(f'%{query}%')
        ).all()
    else:
        projects = Project.query.all()
    return render_template('portfolio.html', projects=projects, query=query)


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact form — saves visitor messages to the database."""
    if request.method == 'POST':
        name    = request.form.get('name', '').strip()
        email   = request.form.get('email', '').strip()
        content = request.form.get('content', '').strip()

        # ---- Validation ----
        if not name or not email or not content:
            flash('All fields are required!', 'danger')
            return redirect(url_for('contact'))

        # Save message
        msg = Message(sender_name=name, email=email, content=content)
        db.session.add(msg)
        db.session.commit()
        flash('Your message has been sent successfully!', 'success')
        return redirect(url_for('contact'))

    return render_template('contact.html')

# =============================================================================
# 5. AUTHENTICATION ROUTES
# =============================================================================

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Admin registration page."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        bio      = request.form.get('bio', '').strip()

        # Validation
        if not username or not password:
            flash('Username and password are required!', 'danger')
            return redirect(url_for('register'))

        if len(password) < 4:
            flash('Password must be at least 4 characters.', 'danger')
            return redirect(url_for('register'))

        if User.query.filter_by(username=username).first():
            flash('Username already exists. Please choose another.', 'warning')
            return redirect(url_for('register'))

        # Create user
        user = User(username=username, bio=bio)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Admin login page."""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        user = User.query.filter_by(username=username).first()
        if user is None or not user.check_password(password):
            flash('Invalid username or password.', 'danger')
            return redirect(url_for('login'))

        login_user(user)
        flash(f'Welcome back, {user.username}!', 'success')
        # Redirect to the page the user originally wanted (or dashboard)
        next_page = request.args.get('next')
        return redirect(next_page or url_for('dashboard'))

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    """Log out the current admin."""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

# =============================================================================
# 6. PROTECTED DASHBOARD ROUTES
# =============================================================================

@app.route('/dashboard')
@login_required
def dashboard():
    """Admin dashboard — shows stats, projects, and messages."""
    projects      = Project.query.filter_by(user_id=current_user.id).all()
    messages      = Message.query.order_by(Message.date_sent.desc()).all()
    total_projects = len(projects)
    total_messages = len(messages)
    return render_template(
        'dashboard.html',
        projects=projects,
        messages=messages,
        total_projects=total_projects,
        total_messages=total_messages
    )

# =============================================================================
# 7. CRUD — PROJECT MANAGEMENT
# =============================================================================

@app.route('/project/new', methods=['GET', 'POST'])
@login_required
def new_project():
    """Create a new project."""
    if request.method == 'POST':
        title       = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        link        = request.form.get('link', '').strip()
        image       = request.files.get('image')

        # Validation
        if not title or not description:
            flash('Title and description are required!', 'danger')
            return redirect(url_for('new_project'))

        # Handle image upload
        image_filename = ''
        if image and image.filename and allowed_file(image.filename):
            image_filename = secure_filename(image.filename)
            image.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))
        elif image and image.filename:
            flash('Invalid image format. Allowed: png, jpg, jpeg, gif, webp.', 'warning')
            return redirect(url_for('new_project'))

        project = Project(
            title=title,
            description=description,
            image_filename=image_filename,
            link=link,
            user_id=current_user.id
        )
        db.session.add(project)
        db.session.commit()
        flash('Project created successfully!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('project_form.html', project=None)


@app.route('/project/<int:project_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_project(project_id):
    """Edit an existing project."""
    project = Project.query.get_or_404(project_id)

    # Ensure the logged-in user owns this project
    if project.user_id != current_user.id:
        abort(403)

    if request.method == 'POST':
        title       = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        link        = request.form.get('link', '').strip()
        image       = request.files.get('image')

        if not title or not description:
            flash('Title and description are required!', 'danger')
            return redirect(url_for('edit_project', project_id=project_id))

        project.title       = title
        project.description = description
        project.link        = link

        # Replace image only if a new one is uploaded
        if image and image.filename and allowed_file(image.filename):
            # Delete old image file if it exists
            if project.image_filename:
                old_path = os.path.join(
                    app.config['UPLOAD_FOLDER'], project.image_filename
                )
                if os.path.exists(old_path):
                    os.remove(old_path)
            image_filename = secure_filename(image.filename)
            image.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))
            project.image_filename = image_filename
        elif image and image.filename:
            flash('Invalid image format. Allowed: png, jpg, jpeg, gif, webp.', 'warning')
            return redirect(url_for('edit_project', project_id=project_id))

        db.session.commit()
        flash('Project updated successfully!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('project_form.html', project=project)


@app.route('/project/<int:project_id>/delete', methods=['POST'])
@login_required
def delete_project(project_id):
    """Delete a project."""
    project = Project.query.get_or_404(project_id)

    if project.user_id != current_user.id:
        abort(403)

    # Delete associated image file
    if project.image_filename:
        img_path = os.path.join(
            app.config['UPLOAD_FOLDER'], project.image_filename
        )
        if os.path.exists(img_path):
            os.remove(img_path)

    db.session.delete(project)
    db.session.commit()
    flash('Project deleted successfully!', 'info')
    return redirect(url_for('dashboard'))

# =============================================================================
# 8. CREATE DATABASE TABLES & RUN
# =============================================================================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # Create tables if they don't exist
    app.run(debug=True)
