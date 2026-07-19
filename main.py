from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import requests
import json

app = FastAPI()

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
    aadhaarNumber: Optional[str] = "NOT_PROVIDED" # Safe Placeholder [Aadhaar Redacted]
    dob: str
    gender: str
    category: str
    state: str
    district: str
    income: str
    occupation: str
    education: str
    disability: str
    bpl: str
    language: Optional[str] = "English"

@app.post("/api/check-eligibility")
async def check_eligibility(data: CitizenData):
    # 🚀 Strictly using the dynamic Localtunnel endpoint you just created
    N8N_WEBHOOK_URL = "https://icy-sheep-sort.loca.lt/webhook/8f42e641-d1a2-4751-925e-002e918ed2b9"
    
    payload = {
        "fullName": data.fullName,
        "mobileNumber": data.mobileNumber,
        "emailAddress": data.emailAddress,
        "dob": data.dob,
        "gender": data.gender,
        "category": data.category,
        "state": data.state,
        "district": data.district,
        "income": data.income,
        "occupation": data.occupation,
        "education": data.education,
        "disability": data.disability,
        "bpl": data.bpl,
        "language": data.language
    }
    
    try:
        # Localtunnel headers to bypass the initial browser warning page
        headers = {
            "Content-Type": "application/json",
            "Bypass-Tunnel-Reminder": "true"
        }
        
        response = requests.post(N8N_WEBHOOK_URL, json=payload, headers=headers, timeout=30)
        
        if response.status_code == 200:
            res_data = response.json()
            
            # Unwrapping n8n list structure safely if needed
            if isinstance(res_data, list) and len(res_data) > 0:
                res_data = res_data[0]
                
            output_content = res_data.get("output", res_data)
            
            # String parsing logic if n8n returns stringified JSON markdown block
            if isinstance(output_content, str):
                try:
                    clean_str = output_content.replace("```json", "").replace("```", "").strip()
                    output_content = json.loads(clean_str)
                except:
                    pass
                    
            final_schemes = output_content.get("schemes", output_content if isinstance(output_content, list) else [])
            
            return {
                "status": "success",
                "schemes": final_schemes
            }
            
        return {"status": "error", "message": f"N8N Node error code {response.status_code}"}
        
    except Exception as e:
        return {"status": "error", "message": str(e)}
