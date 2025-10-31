from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal
import json

def load_data():
    with open('patients.json', 'r') as f:
        data = json.load(f)
    return data

def save_data(data):
    with open('patients.json', 'w') as f:
        json.dump(data, f)

app = FastAPI()

class Patient(BaseModel):
    id: Annotated[str, Field(..., description="The unique identifier for the patient", example="P001")]
    name: Annotated[str, Field(..., description="The full name of the patient", example="John Doe")]
    city: Annotated[str, Field(..., description="The city where the patient resides", example="New York")]
    age: Annotated[int, Field(..., gt=0, lt=120, description="The age of the patient", example=30)]
    gender: Annotated[Literal['male', 'female', 'others'], Field(..., description="The gender of the patient")]
    height: Annotated[float, Field(..., gt=0, description="The height of the patient in meters", example=1.75)]
    weight: Annotated[float, Field(..., gt=0, description="The weight of the patient in kilograms", example=70.5)]

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height ** 2), 2)
    
    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif 18.5 <= self.bmi < 24.9:
            return "Normal weight"
        elif 25 <= self.bmi < 29.9:
            return "Overweight"
        else:
            return "Obese"
        
class PatientUpdate(BaseModel):
    name: Annotated[str | None, Field(default=None)]
    city: Annotated[str | None, Field(default=None)]
    age: Annotated[int | None, Field(default=None, gt=0, lt=120)]
    gender: Annotated[Literal['male', 'female', 'others'] | None, Field(default=None)]
    height: Annotated[float | None, Field(default=None, gt=0)]
    weight: Annotated[float | None, Field(default=None, gt=0)]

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

# path param
@app.get("/patient/{patient_id}")
def view_patient(patient_id: str = Path(..., description="The ID of the patient to retrieve", example="P001")):
    data = load_data()
    patient_data = data.get(patient_id)
    if patient_data:
        return patient_data
    raise HTTPException(status_code=404, detail="Patient not found")

# query param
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

@app.post('/create')
def create_patient(patient: Patient):
    # load existing data
    data = load_data()

    # check if patient ID already exists
    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient with this ID already exists")
    
    # add new patient to the database
    data[patient.id] = patient.model_dump(exclude=['id'])

    # save into json file
    save_data(data)

    return JSONResponse(status_code=201, content={"message": "Patient created successfully"})

# update patient
@app.put('/edit/{patient_id}')
def edit_patient(patient_id: str, patient_update: PatientUpdate):
    # load existing data
    data = load_data()

    # check if patient ID exists
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # update patient data
    existing_data = data[patient_id]
    update_data = patient_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        existing_data[key] = value
    
    # existing data -> pydantic object to recalculate computed fields
    updated_patient = Patient(id=patient_id, **existing_data)
    data[patient_id] = updated_patient.model_dump(exclude=['id'])

    # save into json file
    save_data(data)

    return JSONResponse(status_code=200, content={"message": "Patient updated successfully"})

# delete patient
@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    del data[patient_id]
    save_data(data)
    return JSONResponse(status_code=200, content={"message": "Patient deleted successfully"})