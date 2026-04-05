import os
import io
import cv2
import base64
import numpy as np
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from ai_pipeline import process_image, process_dicom

app = FastAPI(title="AI Dental Image Cleaner API")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Welcome to AI Dental Image Cleaner API"}

@app.post("/api/process-image")
async def process_image_endpoint(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        
        # Try decoding as a standard image (PNG, JPG, etc.) first
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is not None:
            # Run AI processing for standard image
            cleaned_img = process_image(img)
            
            # Encode back to base64
            _, buffer = cv2.imencode(".png", cleaned_img)
            img_base64 = base64.b64encode(buffer).decode("utf-8")
            
            return JSONResponse(status_code=200, content={
                "status": "success",
                "cleaned_image_base64": f"data:image/png;base64,{img_base64}",
                "is_dicom": False
            })
        else:
            # Fallback: Process as DICOM (handles .dcm, .a000, .d000, extensionless files)
            cleaned_img, dicom_bytes = process_dicom(contents)
            
            if cleaned_img is None:
                raise HTTPException(status_code=400, detail="Provided file is not a valid standard image or DICOM format.")
            
            # Encode preview PNG
            _, buffer = cv2.imencode(".png", cleaned_img)
            img_base64 = base64.b64encode(buffer).decode("utf-8")
            
            # Encode resulting DICOM
            dicom_base64 = base64.b64encode(dicom_bytes).decode("utf-8")
            
            return JSONResponse(status_code=200, content={
                "status": "success",
                "cleaned_image_base64": f"data:image/png;base64,{img_base64}",
                "result_dicom_base64": f"data:application/dicom;base64,{dicom_base64}",
                "is_dicom": True
            })

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
