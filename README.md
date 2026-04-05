# AI Dental Image Cleaner

A full-stack AI web application designed to remove metal artifacts from dental X-rays and intraoral photos.

## Scaffolded Architecture

The project is split into two main sections:
- `frontend/`: Next.js 15 (App Router) + Tailwind CSS
- `backend/`: FastAPI + OpenCV/PyTorch for AI processing

## 🚀 How to Run Locally

### 1. Start the Backend

The backend is a FastAPI python server that handles the image processing pipeline.

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the API server:
   ```bash
   uvicorn main:app --reload
   ```
   > The backend will be available at `http://localhost:8000`

### 2. Start the Frontend

The frontend is a React application built with Next.js.

1. Open a new terminal and navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install Node dependencies (if not already installed during scaffold):
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```
   > The frontend will be available at `http://localhost:3000`

***

## ⚙️ AI Pipeline Details

The AI pipeline is simulated in `backend/ai_pipeline.py`. To upgrade this to a full deep learning model for production:
1. Load your trained PyTorch models (e.g., U-Net for masking, LaMa for inpainting) inside `process_image` function or on API startup.
2. Replace the OpenCV thresholding and inpainting with model inferences.
3. The server handles returning base64 encoding back to the frontend.

***

## ☁️ Deployment Steps

### Frontend (Vercel)
1. Push your repository to GitHub.
2. Go to [Vercel](https://vercel.com/) and create a new project.
3. Import your GitHub repository.
4. Set the Framework Preset to **Next.js**.
5. Set the Root Directory to `frontend`.
6. Click **Deploy**.

### Backend (GPU Server / Render / AWS EC2)
1. Push the code to a generic server (e.g., AWS EC2 with GPU or RunPod).
2. Setup the environment and install CUDA-compatible PyTorch.
3. Use Gunicorn with Uvicorn workers to serve the API in production:
   ```bash
   pip install gunicorn
   gunicorn -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:8000
   ```
4. Update the CORS configuration in `backend/main.py` to only allow your Vercel frontend URL.
5. In the frontend (`frontend/src/app/page.tsx`), update the API endpoint from `http://localhost:8000/api/process-image` to your deployed backend URL.
