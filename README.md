NewAites Easy Social 🚀

A lightweight social media application built with FastAPI (backend) and Streamlit (frontend), featuring JWT authentication, media uploads, and a personalized feed.

This project demonstrates real-world backend patterns (auth, async DB, file uploads) paired with a simple but functional frontend.

Features ✨

🔐 User Authentication

Registration & login using FastAPI Users

JWT-based authentication

👤 User Profiles

Retrieve current user info

📸 Post Creation

Upload images and videos

Optional captions

Media stored via ImageKit

🏠 Feed

View all posts in reverse chronological order

Shows post owner email and timestamp

Delete posts you own

🗑️ Post Deletion

Authorization enforced (only owners can delete)

⚡ Async Backend

Async SQLAlchemy + SQLite

🖥️ Streamlit Frontend

Simple UI for login, upload, and feed browsing

Tech Stack 🛠️
Backend

FastAPI

FastAPI Users

SQLAlchemy (Async)

SQLite

Uvicorn

ImageKit

Frontend

Streamlit

Requests

Project Structure 📂
SIMPLE-SOCIAL/
│
├── app/
│   ├── app.py            # FastAPI application
│   ├── db.py             # Database models & session
│   ├── users.py          # FastAPI Users setup
│   ├── schemas.py        # Pydantic schemas
│   ├── image.py          # ImageKit config
│
├── frontend.py           # Streamlit frontend
├── .venv/
├── README.md
└── requirements.txt

Setup Instructions ⚙️
1️⃣ Clone the Repository
git clone https://github.com/charlie-react/NewAites-Easy-Social.git
cd SIMPLE-SOCIAL

2️⃣ Create Virtual Environment
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows

3️⃣ Install Dependencies
pip install -r requirements.txt

4️⃣ Configure Environment Variables

Create a .env file or set environment variables for ImageKit:

IMAGEKIT_PUBLIC_KEY=your_key
IMAGEKIT_PRIVATE_KEY=your_key
IMAGEKIT_URL_ENDPOINT=https://ik.imagekit.io/your_id

5️⃣ Run the Backend
uvicorn app.app:app --reload


Backend will run at:

http://localhost:8000


Swagger docs:

http://localhost:8000/docs

6️⃣ Run the Frontend

In a new terminal:

streamlit run frontend.py


Frontend will run at:

http://localhost:8501

API Overview 🔌
Authentication

POST /auth/register

POST /auth/jwt/login

GET /users/me

Posts

POST /upload – Upload media

GET /feed – Get all posts

DELETE /posts/{post_id} – Delete owned post

Feed Response Format 📦
{
  "user_posts": [
    {
      "id": "uuid",
      "user_id": "uuid",
      "email": "user@example.com",
      "caption": "Hello world",
      "url": "https://ik.imagekit.io/...",
      "file_type": "image",
      "file_name": "photo.jpg",
      "created_at": "2026-01-16T10:22:00",
      "is_owner": true
    }
  ]
}

Security Notes 🔐

JWT tokens are stored in Streamlit session state

Protected routes require authentication

Post deletion checks ownership before execution

Author ✍️

Charles Afolabi
Software Engineering Student
Backend-focused | FastAPI | Python
