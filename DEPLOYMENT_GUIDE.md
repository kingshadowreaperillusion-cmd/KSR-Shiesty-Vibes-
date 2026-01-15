# Permanent Deployment Guide for KSR Shiesty Vibes IDE

This guide will help you deploy your application permanently using free-tier friendly platforms.

## 1. Database: MongoDB Atlas (Free Tier)
1.  Sign up at [MongoDB Atlas](https://www.mongodb.com/cloud/atlas).
2.  Create a new project and a free cluster (Shared Tier).
3.  In "Network Access", add `0.0.0.0/0` (or the specific IPs of your hosting services).
4.  In "Database Access", create a user with read/write permissions.
5.  Get your **Connection String** (e.g., `mongodb+srv://<user>:<password>@cluster.mongodb.net/ksr_ide`).

## 2. Backend: Render (Free Tier)
1.  Sign up at [Render](https://render.com).
2.  Click **New +** > **Web Service**.
3.  Connect your GitHub repository.
4.  Set the following:
    *   **Name**: `ksr-shiesty-backend`
    *   **Root Directory**: (Leave this blank)
    *   **Runtime**: `Python 3`
    *   **Build Command**: `pip install -r requirements.txt`
    *   **Start Command**: `PYTHONPATH=backend gunicorn server:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:$PORT`
5.  Add **Environment Variables**:
    *   `MONGO_URL`: Your MongoDB Atlas connection string.
    *   `DB_NAME`: `ksr_ide`
    *   `JWT_SECRET`: A long random string (e.g., `your-secret-key-123`).
    *   `ALLOWED_ORIGINS`: Your Vercel frontend URL (e.g., `https://ksr-shiesty-frontend.vercel.app`). Use `*` to allow all during setup.
6.  Copy the generated URL (e.g., `https://ksr-shiesty-backend.onrender.com`).

## 3. Frontend: Vercel (Free Tier)
1.  Sign up at [Vercel](https://vercel.com).
2.  Click **Add New** > **Project**.
3.  Import your GitHub repository.
4.  Set the following:
    *   **Framework Preset**: `Create React App`
    *   **Root Directory**: `frontend`
5.  Add **Environment Variables**:
    *   `REACT_APP_BACKEND_URL`: The URL of your Render backend (from step 2).
6.  Click **Deploy**.

## 4. Final Steps
*   Once both are deployed, your IDE will be live permanently!
*   The configuration files (`Dockerfile`, `vercel.json`, `render.yaml`) have already been added to your repository to make this process easier.
