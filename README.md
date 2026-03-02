Bitespeed Backend Task – Identity Reconciliation
🚀 Overview

This project implements the Identity Reconciliation service for the Bitespeed Backend Internship assignment.

The service exposes a single API endpoint:

POST /identify

It links customer contacts based on shared email or phoneNumber and maintains:

One primary contact (oldest)

Multiple secondary contacts linked to the primary

🏗 Tech Stack

Python 3

FastAPI

SQLAlchemy

SQLite

📂 Project Structure
bitespeed-task/
│
├── main.py
├── database.py
├── models.py
├── schemas.py
├── contacts.db
└── README.md
⚙️ Setup Instructions
1️⃣ Clone the Repository
git clone <your-repo-link>
cd bitespeed-task
2️⃣ Create Virtual Environment
python -m venv venv
Activate:

Windows

venv\Scripts\activate

Mac/Linux

source venv/bin/activate
3️⃣ Install Dependencies
pip install fastapi uvicorn sqlalchemy
▶️ Run the Server
uvicorn main:app --reload

Server runs at:

http://127.0.0.1:8000

Swagger docs available at:

http://127.0.0.1:8000/docs
📬 API Specification
Endpoint
POST /identify
Request Body
{
  "email": "string (optional)",
  "phoneNumber": "string (optional)"
}

At least one field must be provided.

Response Format
{
  "contact": {
    "primaryContactId": number,
    "emails": ["string"],
    "phoneNumbers": ["string"],
    "secondaryContactIds": [number]
  }
}
🧠 Business Logic

If no matching contact exists:

Create new primary contact.

If matching contact exists:

Fetch all linked contacts.

Determine the oldest primary.

Convert newer primaries into secondary.

Create new secondary if new email/phone is provided.

Return consolidated contact response.

The oldest contact always remains primary.

🧪 Sample Test Case
Request
{
  "email": "lorraine@hillvalley.edu",
  "phoneNumber": "123456"
}
Response
{
  "contact": {
    "primaryContactId": 1,
    "emails": ["lorraine@hillvalley.edu"],
    "phoneNumbers": ["123456"],
    "secondaryContactIds": []
  }
}
🗄 Database Schema
Field	Type	Description
id	Integer	Primary Key
email	String	Nullable
phoneNumber	String	Nullable
linkedId	Integer	Points to primary
linkPrecedence	String	primary / secondary
createdAt	DateTime	Creation time
updatedAt	DateTime	Updated time
deletedAt	DateTime	Soft delete