import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from app.routers import books, categories, auth, borrow, admin

app = FastAPI(
    title="Library Management System",
    description="A complete Library Management System REST API built with FastAPI",
    version="1.0.0"
)

# Configure CORS (Cross-Origin Resource Sharing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers with versioning prefix '/api/v1'
app.include_router(auth.router, prefix="/api/v1")
app.include_router(books.router, prefix="/api/v1")
app.include_router(categories.router, prefix="/api/v1")
app.include_router(borrow.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")

# Serve the HTML frontend at the root URL "/"
@app.get("/", response_class=HTMLResponse)
def read_root():
    # Load index.html from app/static/index.html
    current_dir = os.path.dirname(os.path.abspath(__file__))
    html_path = os.path.join(current_dir, "static", "index.html")
    
    with open(html_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/health")
def health_check():
    return {"status": "healthy", "database": "connected_to_postgres"}
