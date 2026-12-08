
# HikeSphere

HikeSphere is a Django web application for discovering hiking trails, exploring locations, organizing hiking activities, and sharing experiences through trail reviews.

The project was developed as an individual project for the Django Advanced course at SoftUni.

## Live Demo

The application is deployed on Render:

[https://hikesphere.onrender.com](https://hikesphere.onrender.com)

## Features

- User registration, login, and logout
- Custom Django user model
- User profiles with biography, location, and profile pictures
- Browse and explore hiking trails
- Filter trails by difficulty and location
- Sort trails by name and distance
- Manage hiking locations
- Organize hiking activities
- Request and approve activity participation
- Manage favorite trails
- Write, edit, and delete trail reviews
- Rating system for hiking trails
- User notifications
- Role-based access control
- Automatic creation of user groups and permissions after migrations
- REST API for hiking trails
- Asynchronous notification processing with Celery
- Custom 404 and 500 error pages

## Technologies

- Python
- Django
- Django REST Framework
- PostgreSQL
- Celery
- Redis
- HTML
- CSS
- WhiteNoise
- Gunicorn
- Pillow

## Project Structure

The project is organized into separate Django applications, each responsible for a specific part of the functionality.

| Application | Responsibility |
|---|---|
| `accounts` | Custom user model, profiles, registration, authentication |
| `trails` | Hiking trails, categories, features, trail API |
| `locations` | Hiking locations and geographical information |
| `activities` | Hiking activities and participant management |
| `reviews` | Trail reviews and ratings |
| `favorites` | User favorite trails |
| `notifications` | User notifications and Celery tasks |

The main project configuration is located in the `config` package.

## Requirements

- Python 3.15.2
- PostgreSQL
- Redis
- pip

All Python dependencies are listed in `requirements.txt`.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/bLooDaMoRe/HikeSphere.git
cd HikeSphere
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root directory.

Use the following example for a local PostgreSQL setup:

```env
SECRET_KEY=replace-with-your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=hikesphere_db
DB_USER=postgres
DB_PASSWORD=your-database-password
DB_HOST=localhost
DB_PORT=5432

REDIS_URL=redis://127.0.0.1:6379/0
```

The `.env.example` file contains the sample local configuration.

Never commit real credentials or secret keys to the repository.

### 5. Create the PostgreSQL database

Create a PostgreSQL database and configure the database credentials in your `.env` file.

The application also supports database configuration through `DATABASE_URL`, which is used by the production deployment.

### 6. Apply migrations

```bash
python manage.py migrate
```

After migrations, the application automatically creates the required user groups and assigns their permissions.

The following groups are configured:

**Hikers**

- View activities
- View favorite trails
- Add favorite trails
- View locations
- View trails

**Trail Managers**

- View activities
- Add, change, delete, and view locations
- Add, change, delete, and view trail categories
- Add, change, delete, and view trail features
- Add, change, delete, and view trails

New users are automatically assigned to the `Hikers` group during registration.

### 7. Create an administrator

```bash
python manage.py createsuperuser
```

### 8. Start the development server

```bash
python manage.py runserver
```

Open the application:

http://127.0.0.1:8000/

## Environment Variables

The application reads configuration from environment variables.

| Variable | Description |
|---|---|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | Enables or disables debug mode |
| `ALLOWED_HOSTS` | Allowed application hostnames |
| `DB_NAME` | PostgreSQL database name |
| `DB_USER` | PostgreSQL username |
| `DB_PASSWORD` | PostgreSQL password |
| `DB_HOST` | PostgreSQL host |
| `DB_PORT` | PostgreSQL port |
| `DATABASE_URL` | Optional database connection URL |
| `REDIS_URL` | Redis connection URL |
| `CSRF_TRUSTED_ORIGINS` | Optional trusted origins for CSRF protection |

When `DATABASE_URL` is provided, it takes precedence over the individual database settings.

## Database and Models

The application uses PostgreSQL as its relational database.

The main models include:

- `User` – custom user model extending Django's `AbstractUser`
- `Profile` – additional user information and profile picture
- `Trail` – hiking trail information
- `Category` – trail categories
- `Feature` – trail features
- `Location` – geographical locations
- `Activity` – organized hiking activities
- `Participation` – user participation in activities
- `Review` – trail reviews and ratings
- `Favorite` – user's favorite trails
- `Notification` – notifications sent to users

The database uses foreign key, many-to-many, and one-to-one relationships to connect related data.

## Authentication and Permissions

HikeSphere uses Django authentication and a custom user model.

The application provides:

- User registration
- Login and logout
- Private user profiles
- Group-based permissions
- Owner-based access restrictions for user-managed content

Two groups are automatically created after migrations:

- `Hikers`
- `Trail Managers`

Permissions are assigned automatically through the application's post-migration signal.

## REST API

The application provides a REST API for accessing hiking trails.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/trails/api/` | Retrieve the list of trails |
| GET | `/trails/api/<id>/` | Retrieve details for a specific trail |

The list endpoint supports filtering by difficulty and location.

Examples:

```text
/trails/api/?difficulty=easy
/trails/api/?location=1
```

The API uses Django REST Framework serializers and API views.

The trail API endpoints allow public read access.

## Asynchronous Tasks

HikeSphere uses Celery and Redis for asynchronous notification processing.

The `create_notification` task creates notifications for users in the background.

Notifications are triggered by activity-related actions, such as:

- New participation requests
- Approved participation requests

For local development, start Redis and run a Celery worker:

```bash
celery -A config worker --loglevel=info
```

The Django application and Celery worker must be running, and Redis must be accessible, for background tasks to be processed.

## Static and Media Files

Static files are configured through Django's static files system and WhiteNoise.

In production, WhiteNoise serves compressed static files.

User-uploaded profile pictures are stored using Django's media file configuration under the `media/` directory.

For production deployments, persistent or external storage should be configured if uploaded files need to survive application redeployments.

## Django Admin

The administration panel is available at:

http://127.0.0.1:8000/admin/

Administrators can manage application data, users, groups, and permissions through the Django Admin interface.

## Testing

The project includes automated tests for application functionality, user-related features, views, and custom logic.

Run the test suite with:

```bash
python manage.py test
```

## Deployment

The application is deployed on Render:

[https://hikesphere.onrender.com](https://hikesphere.onrender.com)

The production configuration uses environment variables and PostgreSQL.

Before deployment, configure the required environment variables and database connection in the hosting platform.

Database migrations must be applied after deployment:

```bash
python manage.py migrate
```

The application uses Gunicorn as its production WSGI server.

Redis and a Celery worker must also be configured in the hosting environment for asynchronous notifications to work.

## Project Information

HikeSphere is an individual educational project developed for the Django Advanced course at SoftUni.

The project demonstrates Django application architecture, relational database design, authentication, permissions, form validation, class-based views, REST API development, asynchronous tasks, automated testing, and cloud deployment.
