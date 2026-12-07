
# HikeSphere

HikeSphere is a Django web application for discovering hiking trails, exploring locations, organizing hiking activities, and sharing trail reviews.

## Live Demo

Explore the deployed application:

**[HikeSphere Live Demo](https://hikesphere.onrender.com)**

## Features

- User registration, login, and logout
- Custom user model and user profiles
- Hiking locations and trail management
- Trail categories and features
- Hiking activities and participant management
- Favorite trails
- Trail reviews and ratings
- Role-based access control with Hikers and Trail Managers groups
- Automatic creation of user groups and permissions after database migrations
- REST API for hiking trails
- PostgreSQL database
- Static files and profile image uploads

## Technologies

- Python
- Django
- Django REST Framework
- PostgreSQL
- HTML and CSS

## Requirements

- Python 3.15.2
- PostgreSQL
- pip

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/bLooDaMoRe/HikeSphere.git
   cd HikeSphere
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   Windows PowerShell:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a PostgreSQL database and configure the environment variables using the `.env.example` file.

5. Apply migrations:

   ```bash
   python manage.py migrate
   ```

   The application automatically creates the following groups and assigns their permissions after migrations:

   - **Hikers** – permissions to view trails, locations, and activities, and to add and view favorite trails.
   - **Trail Managers** – permissions to manage trails, categories, features, and locations, and to view activities.

6. Create an administrator:

   ```bash
   python manage.py createsuperuser
   ```

7. Start the development server:

   ```bash
   python manage.py runserver
   ```

8. Open:

   `http://127.0.0.1:8000/`

## Environment Variables

The application requires the following environment variables:

- `SECRET_KEY`
- `DEBUG`
- `ALLOWED_HOSTS`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`

See `.env.example` for the configuration format.

## Database Setup

The project uses PostgreSQL. Create a database and a database user before running migrations.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/trails/api/` | List hiking trails |
| GET | `/trails/api/<id>/` | Retrieve trail details |

The list endpoint supports filtering by difficulty and location.

Examples:

- `/trails/api/?difficulty=easy`
- `/trails/api/?location=1`

## Django Admin

The administration panel is available at:

`http://127.0.0.1:8000/admin/`

## Tests

Run the automated tests:

```bash
python manage.py test
```

## Deployment

The application is deployed on Render and uses PostgreSQL.

Database migrations automatically create the required user groups and assign their permissions.

## Project Information

This project was developed as an individual educational project for the Django Advanced course at SoftUni.
