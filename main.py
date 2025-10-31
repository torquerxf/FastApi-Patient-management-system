from fastapi import FastAPI, Path, HTTPException, Query
import json

def load_data():
    with open('patients.json', 'r') as f:
        data = json.load(f)
    return data

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Patiennt management system api"}

@app.get("/about")
def about():
    return {"message": "TA fully funcitonal api to manage patients data"}

@app.get("/view")
def view():
    data = load_data()
    return data

@app.get("/patient/{patient_id}")
def view_patient(patient_id: str = Path(..., description="The ID of the patient to retrieve", example="P001")):
    data = load_data()
    patient_data = data.get(patient_id)
    if patient_data:
        return patient_data
    raise HTTPException(status_code=404, detail="Patient not found")

@app.get("/sort")
def sort_patients(sort_by: str = Query(..., description="Sort on the basis of height, weight, or bmi"), order: str = Query("asc", description="Order of sorting: asc or desc")):
    
    valid_fields = {"height", "weight", "bmi"}
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort_by field. Must be one of {valid_fields}")
    
    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Invalid order. Must be 'asc' or 'desc'")
    
    data = load_data()
    sorted_data = sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=False if order == "asc" else True)
    
    return sorted_data