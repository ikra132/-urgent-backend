# URGENT Backend

**A Microservices-Based Platform for Professional Services Management**

URGENT is a backend application built with Django and Django REST Framework, following a microservices architecture. It provides authentication, administration, professional profile management, and a professional directory, with asynchronous communication between services using RabbitMQ.

## Architecture

The backend consists of four independent Django services:

| Service | Responsibility |
|---|---|
| User Authentication | User registration, login, authentication, and role management |
| Administration | Professional moderation, approval, rejection, and account management |
| Professional Profile | Professional registration, profile management, and profile updates |
| Directory | Public professional directory, search, and reviews |

### Architecture Overview

```text
                 FRONTEND
              React Application
                     |
                REST APIs
                     |
       +-------------+-------------+
       |             |             |
   User Auth   Administration   Professional
     Service      Service       Profile Service
       |             |             |
       +-------------+-------------+
                     |
              Directory Service
                     |
          +----------+----------+
          |                     |
      PostgreSQL             RabbitMQ
       Databases           Event Broker
                                |
                         Event Consumers
```

Each service is independently structured and communicates through REST APIs and asynchronous events where appropriate.

## Technologies

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| Django 5.2 | Web framework |
| Django REST Framework | REST API development |
| Simple JWT | JWT authentication |
| PostgreSQL 17 | Relational database |
| RabbitMQ 4 | Asynchronous messaging |
| Pika | RabbitMQ client |
| Psycopg 3 | PostgreSQL driver |
| Docker Compose | Infrastructure management |
| Python-dotenv | Environment configuration |

## Inter-Service Communication

The system uses RabbitMQ with a topic exchange named `professional_events`.

The main event-driven workflows include:

- **ProfessionalCreated:** Notifies the Administration and Directory services when a professional is created.
- **ProfessionalModerationDecided:** Notifies the Professional Profile service about an administrative moderation decision.
- **ProfessionalUpdated / StatusChanged:** Synchronizes professional information and status with the Directory service.

Background consumers process these events asynchronously.

## Project Structure

```text
urgent-backend/
│
├── services/
│   ├── user_auth/
│   ├── administration/
│   ├── professional_profile/
│   └── directory/
│
├── infrastructure/
│   ├── consul/
│   ├── postgres/
│   ├── rabbitmq/
│   └── traefik/
│
├── database_backups/
├── docs/
├── tests/
│
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── start_consumers.bat
└── README.md
```

## Prerequisites

Make sure you have installed:

- Python 3.12 or compatible version
- PostgreSQL 17
- Docker Desktop with Docker Compose
- Git

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/ikra132/-urgent-backend.git
cd -urgent-backend
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```cmd
venv\Scripts\activate
```

On Linux/macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file based on the example:

```bash
copy .env.example .env
```

On Linux/macOS:

```bash
cp .env.example .env
```

Configure the database credentials, RabbitMQ connection, service URLs, JWT settings, allowed hosts, and CORS origins according to your environment.

**Important:** Never commit your `.env` file or expose passwords and secret keys publicly.

### 5. Start infrastructure services

Start PostgreSQL and RabbitMQ using Docker Compose:

```bash
docker compose up -d
```

Check container status:

```bash
docker compose ps
```

The current Compose configuration starts the PostgreSQL and RabbitMQ infrastructure containers. The Django services and event consumers are started separately.

### 6. Run database migrations

Run migrations for each Django service:

```bash
cd services/user_auth
python manage.py migrate
```

```bash
cd ../administration
python manage.py migrate
```

```bash
cd ../professional_profile
python manage.py migrate
```

```bash
cd ../directory
python manage.py migrate
```

### 7. Start the Django services

Open separate terminal windows and start each service:

**User Authentication — Port 8001**

```bash
cd services/user_auth
python manage.py runserver 8001
```

**Administration — Port 8004**

```bash
cd services/administration
python manage.py runserver 8004
```

**Professional Profile — Port 8002**

```bash
cd services/professional_profile
python manage.py runserver 8002
```

**Directory — Port 8003**

```bash
cd services/directory
python manage.py runserver 8003
```

### 8. Start RabbitMQ consumers

On Windows, from the repository root:

```cmd
start_consumers.bat
```

This starts the background consumer processes responsible for handling asynchronous events.

## Environment Configuration

The `.env.example` file provides the main configuration variables, including:

- Django debug mode and allowed hosts.
- JWT signing configuration.
- Authentication, administration, profile, and directory service URLs.
- RabbitMQ connection settings.
- Consul connection settings.
- CORS configuration.

Update these values according to your local or deployment environment.

## Frontend Integration

The backend exposes REST APIs consumed by the React frontend.

The frontend communicates with the following services:

- Authentication API
- Administration API
- Professional Profile API
- Directory API

The frontend is maintained in a separate repository:

[**Sellekni Frontend — GitHub**](https://github.com/kholoudak/sellekni)

## Development Notes

- Each microservice has its own Django project configuration and database.
- PostgreSQL data is persisted using Docker volumes.
- RabbitMQ handles asynchronous inter-service event communication.
- Background consumers process events independently of HTTP requests.
- Environment-specific configuration should be stored in `.env`, not hardcoded into source files.

## Contributors

Developed as part of the URGENT university project.

---

**URGENT Backend** — Microservices architecture for professional services management.
