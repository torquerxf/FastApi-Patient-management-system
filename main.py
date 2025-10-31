from fastapi import FastAPI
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