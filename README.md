# Personal Expense Tracker API

A RESTful Personal Expense Tracker API built using **FastAPI, SQLAlchemy 2.0, PostgreSQL, and Pydantic v2**.

The application helps users manage their personal finances by tracking income, expenses, accounts, categories, budgets, and recurring transactions. It also provides dashboard reports and monthly financial summaries.

## Features

### 1. Authentication and User Management
- User registration
- Secure password hashing using Argon2
- JWT-based authentication
- Authenticated user profile
- User-specific data access

### 2. Account Management
- Create, retrieve, update, and delete accounts
- Support for cash, savings, current accounts, credit cards, and wallets
- Support for multiple currencies
- Opening balance management

### 3. Category Management
- Create and manage income categories
- Create and manage expense categories
- User-specific categories
- Duplicate category validation

### 4. Transaction Management
- Create, retrieve, update, and delete transactions
- Track income and expenses
- Associate transactions with accounts and categories
- Filter by transaction type, account, category, and date range
- Search transactions
- Pagination and sorting

### 5. Budget Management
- Create monthly category budgets
- Update and delete budgets
- Track budget utilization
- Calculate remaining budget
- Identify exceeded budgets

### 6. Recurring Transactions
- Create daily, weekly, and monthly recurring transactions
- Configure start and end dates
- Activate and deactivate recurring schedules
- Automatically generate transactions
- Prevent duplicate recurring transaction occurrences
- Background scheduler using APScheduler

### 7. Dashboard and Reports
- Monthly income and expense summary
- Net savings calculation
- Transaction count
- Account balance report
- Opening balance, income, and expense calculations

**Note:** Expense breakdown by category, daily reports, and CSV export are planned enhancements and are not yet implemented.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API framework |
| SQLAlchemy 2.0 | ORM and database operations |
| PostgreSQL | Relational database |
| Pydantic v2 | Data validation |
| Pydantic Settings | Environment configuration |
| Alembic | Database migrations |
| PyJWT | JWT authentication |
| pwdlib / Argon2 | Password hashing |
| APScheduler | Recurring transaction scheduling |
| Uvicorn | ASGI server |

## Project Structure

```text
expense_tracker/
│
├── app/
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   ├── jwt.py
│   │   └── ...
│   │
│   ├── database/
│   │   ├── base.py
│   │   ├── connection.py
│   │   └── session.py
│   │
│   ├── dependencies/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── routers/
│   └── main.py
│
├── alembic/
│   ├── versions/
│   └── env.py
│
├── tests/
│
├── .env.example
├── .gitignore
├── alembic.ini
├── requirements.txt
├── docker-compose.yml
└── run_recurring_scheduler.py
```

## Prerequisites

Install the following before running the application:

- Python 3.12 or later
- PostgreSQL 15 or later
- Git

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/expense-tracker-api.git
cd expense-tracker-api
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root.

Example:

```env
DATABASE_URL=postgresql+psycopg://expense_user:YOUR_PASSWORD@localhost:5432/expense_tracker_db

SECRET_KEY=YOUR_SECRET_KEY

ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Generate a secure secret key instead of using the example value.

### 6. Create the PostgreSQL database

Create a database named:

```sql
CREATE DATABASE expense_tracker_db;
```

Configure your PostgreSQL username and password in the `.env` file.

Ensure that the database user has the required schema permissions.

### 7. Run database migrations

```bash
alembic upgrade head
```

### 8. Start the FastAPI application

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at:

http://127.0.0.1:8000

## API Documentation

FastAPI provides interactive API documentation.

Swagger UI:

http://127.0.0.1:8000/docs

ReDoc:

http://127.0.0.1:8000/redoc

Use the Swagger Authorize option to provide your JWT access token when testing protected endpoints.

## Running the Recurring Transaction Scheduler

The recurring transaction scheduler runs separately from the FastAPI application.

Open a second terminal, activate the virtual environment, and run:

```bash
python run_recurring_scheduler.py
```

Keep the scheduler process running to process due recurring transactions.

For production deployment, configure a reliable process manager or operating-system scheduler and ensure that only the intended scheduler service is running.

## Database Migrations

Generate a migration after changing SQLAlchemy models:

```bash
alembic revision --autogenerate -m "describe your changes"
```

Review the generated migration before applying it.

Apply migrations:

```bash
alembic upgrade head
```

## Security

- Passwords are hashed using Argon2.
- Authentication uses JWT access tokens.
- User-owned records are scoped to the authenticated user.
- Database credentials and secret keys are stored in environment variables.
- Passwords and secret keys should never be committed to GitHub.

## Future Enhancements

- Expense breakdown by category
- Daily and monthly detailed reports
- CSV report export
- Dashboard visualizations
- Automated tests and improved test coverage
- Docker-based deployment
- Production deployment and monitoring

## Author

Developed as a Python backend development project using FastAPI, SQLAlchemy, PostgreSQL, and related technologies.

## License

This project is available for learning and portfolio demonstration purposes. Add an appropriate open-source license if you intend to distribute or reuse it publicly.