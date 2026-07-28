# Assignment 1

The assignment is implemented as a minimal two-part app: a React + Vite frontend and a FastAPI + SQLAlchemy backend.

## 1. Overall Architecture

- Frontend: React + Vite + plain CSS
- Backend: FastAPI + SQLAlchemy
- Database: PostgreSQL
- LLM integration: Google Gemini API

The frontend will talk only to the FastAPI backend. The backend will contain all business logic, database access, and Gemini API integration. PostgreSQL will store the application data. The frontend will remain minimal and focused on the required assignment flow.

## 2. Folder Structure

```text
project/
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── src/
│   └── vite.config.js
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   ├── .env.example
│   └── requirements.txt
└── README.md
```

- `frontend/`: React application built with Vite and plain CSS
- `frontend/`: minimal React app with the assignment sample product prefilled
- `backend/`: FastAPI application with SQLAlchemy models, routes, services, and uploaded-image storage
- `README.md`: assignment overview and implementation notes

## 3. User Flow

1. The user opens the frontend.
2. The user performs the single assignment flow defined by the requirements.
3. The frontend sends the request to the backend.
4. The backend processes the request, interacts with the database if needed, and calls Gemini if required.
5. The backend returns the response to the frontend.
6. The frontend displays the result in a minimal UI.

## 4. Backend Flow

1. Receive the request from the frontend.
2. Validate input.
3. Use SQLAlchemy for database access.
4. Call the Google Gemini API when the request needs LLM processing.
5. Return a clean JSON response to the frontend.

## 5. Database Flow

1. The backend connects to PostgreSQL using SQLAlchemy.
2. SQLAlchemy models define the tables.
3. The backend reads and writes data through the ORM.
4. PostgreSQL remains the single source of truth for persisted data.
5. Each job stores the product name, product description, uploaded image URL, generated prompt, generated image URL, and status.

## 6. API Flow

1. The frontend calls a FastAPI endpoint.
2. FastAPI validates the payload.
3. The route delegates to backend service logic.
4. The service layer may query PostgreSQL and/or call Gemini.
5. The API returns JSON to the frontend.

## Backend Endpoints

- `POST /generate`
- `GET /jobs/{id}`
- `GET /health`

## Default Demo Data

- Product Name: `Florentine Wooden Salad Bowl`
- Product Description: `A match made in summer - salads and wooden bowls. Handpainted on mango wood, this compact salad bowl serves a supper for two.`
- Reference Product Image: `https://www.chumbak.com/cdn/shop/files/1_0e96da8e-e4d6-4e42-883c-56c29524d41a.jpg`

## Environment Variables

- `DATABASE_URL`
- `GEMINI_API_KEY`

## Current State

- Project folders created
- Backend implemented
- Frontend implemented
- No extra APIs, auth, Redis, Docker, or background workers added
