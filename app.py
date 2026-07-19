from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests

app = FastAPI()

# Frontend se connect karne ke liye CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class CitizenData(BaseModel):
    fullName: str
    mobileNumber: str
    emailAddress: str
    aadhaarNumber: str
    dob: str
    gender: str
    category: str
    state: str
    district: str

# ⚠️ YAHAN PAR HUMNE N8N KA URL JOD DIYA HAIN
N8N_WEBHOOK_URL = "http://localhost:5678/webhook/civic-assist"

@app.get("/")
def home():
    return {"message": "Python FastAPI Backend is Running!"}

@app.post("/api/check-eligibility")
def check_eligibility(data: CitizenData):
    print("Received Data Locally:", data.fullName)
    
    try:
        # Yeh line aapka data n8n local server ke paas bhejegi
        response = requests.post(N8N_WEBHOOK_URL, json=data.dict(), timeout=10)
        
        # n8n se jo bhi response aayega wo frontend ko dikhega
        return {"status": "success", "n8n_response": response.text}
    except Exception as e:
        return {"status": "error", "message": str(e)}