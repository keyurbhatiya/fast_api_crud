# Library Management System API

A professional, production-ready RESTful Web API for a Library Management System built from scratch using **FastAPI**, **SQLAlchemy ORM**, **PostgreSQL**, and **Pydantic v2**.

---

## Features

1. **Authentication & Authorization**: OAuth2 password flow with JWT Bearer tokens and custom Role-Based Access Control (RBAC) supporting `admin`, `librarian`, and `member` roles.
2. **Book Management**: Create, list, fetch, update, and delete books with ISBN uniqueness validation, paging tracking, and category associations.
3. **Category Management**: Organize books into categories with nested book listings.
4. **Dynamic Search & Pagination**: Query parameters to perform case-insensitive keyword searches, filter by category/availability, and paginate records with `limit` and `skip`.
5. **Borrow & Return System**: Transaction-safe checkouts tracking issue dates, due dates, return statuses, and active borrowing limits. Includes automatic late fine calculation.
6. **Admin Reports**: Dynamic aggregate reports showing total book counts, member counts, active loans, overdue items, and a list of most popular (most borrowed) books.
7. **Database Migrations**: Integrated with Alembic to manage database revisions.
8. **Automated Testing**: 100% test coverage using Pytest and a temporary SQLite in-memory database override.

---

## Technology Stack

* **Web Framework**: FastAPI (ASGI)
* **ASGI Server**: Uvicorn
* **Database ORM**: SQLAlchemy 2.0
* **Database Engine**: PostgreSQL
* **Validation**: Pydantic v2
* **Migrations**: Alembic
* **Password Security**: Passlib (Bcrypt)
* **Testing Suite**: Pytest & Httpx

---

## Directory Structure

```text
library_management_fastapi_crud/
├── alembic/              # Database migration history and env
├── app/                  # Application packages
│   ├── core/             # Security configurations & JWT logic
│   │   └── security.py
│   ├── routers/          # HTTP request handlers (routers)
│   │   ├── admin.py
│   │   ├── auth.py
│   │   ├── books.py
│   │   ├── categories.py
│   │   └── borrow.py
│   ├── schemas/          # Pydantic validation schemas
│   │   ├── admin.py
│   │   ├── books.py
│   │   ├── categories.py
│   │   └── users.py
│   ├── database.py       # SQLAlchemy engine and session setup
│   ├── dependencies.py   # Injected route dependencies (get_db, RBAC)
│   ├── main.py           # API initialization & middleware configuration
│   └── models.py         # SQLAlchemy DB models (tables)
├── tests/                # Automated API testing suite
│   └── test_api.py
├── .env                  # Local environment credentials (ignored)
├── .gitignore            # Git exclusion targets
├── alembic.ini           # Alembic migration configuration
├── requirements.txt      # Python package requirements
└── main.py               # Root pointer placeholder file
```

---

## API Endpoints

All routes are versioned and prefixed with `/api/v1`.

### 🔐 Authentication (`/api/v1/auth`)
| Method | Endpoint | Description | Access Control |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/auth/register` | Register a new user account | Public |
| `POST` | `/api/v1/auth/login` | Authenticate user credentials and return a JWT access token | Public |
| `GET` | `/api/v1/auth/me` | Fetch profile details of the currently logged-in user | Authenticated User |

### 📚 Book Management (`/api/v1/books`)
| Method | Endpoint | Description | Access Control |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/books/` | Create a new book entry | Admin / Librarian |
| `GET` | `/api/v1/books/` | List and search books (supports filters: `search`, `category_id`, `available_only`, `skip`, `limit`) | Public |
| `GET` | `/api/v1/books/{book_id}` | Fetch details of a single book by ID | Public |
| `GET` | `/api/v1/books/isbn/{isbn}` | Fetch details of a single book by ISBN | Public |
| `PATCH` | `/api/v1/books/{book_id}` | Partially update a book's metadata | Admin / Librarian |
| `DELETE` | `/api/v1/books/{book_id}` | Remove a book entry from the library | Admin Only |

### 🏷️ Category Management (`/api/v1/categories`)
| Method | Endpoint | Description | Access Control |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/categories/` | Create a new category | Admin / Librarian |
| `GET` | `/api/v1/categories/` | List all categories | Public |
| `GET` | `/api/v1/categories/{category_id}` | Fetch category details and all associated books (nested list) | Public |
| `PATCH` | `/api/v1/categories/{category_id}` | Update category name | Admin / Librarian |
| `DELETE` | `/api/v1/categories/{category_id}` | Delete a category and cascade delete all its books | Admin Only |

### ⏳ Borrow & Return (`/api/v1/borrow`)
| Method | Endpoint | Description | Access Control |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/borrow/{book_id}` | Borrow an available copy of a book | Authenticated User |
| `POST` | `/api/v1/borrow/{borrow_id}/return` | Return a borrowed book and calculate late fines if applicable | Authenticated User |
| `GET` | `/api/v1/borrow/my-active` | List all active borrowings for the logged-in user | Authenticated User |
| `GET` | `/api/v1/borrow/my-history` | Fetch complete borrowing history for the logged-in user | Authenticated User |

### 📊 Admin Reports & Stats (`/api/v1/admin`)
| Method | Endpoint | Description | Access Control |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/admin/users` | List all registered users | Admin Only |
| `GET` | `/api/v1/admin/borrowings` | List all borrow records across the system (paginated) | Admin / Librarian |
| `GET` | `/api/v1/admin/overdue` | List all currently active overdue loans | Admin / Librarian |
| `GET` | `/api/v1/admin/statistics` | Retrieve dashboard totals (total books, members, active loans, overdue) | Admin Only |
| `GET` | `/api/v1/admin/most-borrowed-books` | Retrieve top popular books ranked by borrow counts | Admin / Librarian |

---

## Getting Started

### 1. Prerequisites
Ensure you have Python 3.8+ installed on your system.

### 2. Database Setup
1. Open pgAdmin.
2. Create a new database named `library_db`.

### 3. Installation
1. Clone the project and navigate to the directory:
   ```bash
   cd library_management_fastapi_crud
   ```
2. Activate your virtual environment:
   * **Windows (PowerShell)**:
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   * **Linux/macOS**:
     ```bash
     source .venv/bin/activate
     ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### 4. Configure Environment Variables
Open the `.env` file in the root directory and update your database credentials:
```env
DATABASE_URL=postgresql://postgres:<your_postgres_password>@localhost:5432/library_db
SECRET_KEY=<your_generated_random_secret_key>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 5. Run Database Migrations
Run the following command to update your PostgreSQL database:
```bash
alembic upgrade head
```

### 6. Run the Application
Start the ASGI development server:
```bash
uvicorn app.main:app --reload
```
The API is now running locally at `http://127.0.0.1:8000`.

---

## Testing & API Documentation

### Interactive Documentation
Open your browser and navigate to:
* **Swagger UI Docs**: `http://127.0.0.1:8000/docs` (Supports logging in via "Authorize" flow to test secured routes).
* **ReDoc**: `http://127.0.0.1:8000/redoc`

### Run Automated Tests
To execute the Pytest suite, run:
```bash
pytest -v
```
*(Tests run in isolation on a temporary SQLite in-memory database and will not modify your PostgreSQL data).*
