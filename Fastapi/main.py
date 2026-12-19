from email.policy import HTTP
from fastapi import FastAPI, HTTPException, Path , Query
import json

app = FastAPI()
"""
GET: TO Just Show the Message

"""

@app.get("/")

def greet():
    return "Hello, welcome to FastAPI!"

#helper function
def Get_data():
    with open("students.json","r") as file:
        return json.load(file)
@app.get("/students")
def get_students():
    return Get_data()

#Path Parameters are used to capture values from the URL path. They are defined in the route path using curly braces {} and can be accessed as function parameters in the corresponding endpoint function.
@app.get("/students/{student_id}")
def get_student(student_id: str = Path(...),description="The ID of the student to retrieve",example="S001"):
    data = Get_data()
    if student_id not in data:
        raise HTTPException(
            status_code=404, 
            detail=f"Student with id {student_id} not found")
    return data[student_id]


#Query Parameters are used to capture values from the query string of the URL. They are defined as function parameters with default values or using the Query class from FastAPI. Query parameters are optional by default, but you can make them required by setting a default value of None and using the ... ellipsis.
@app.get("/filter")
def filter_students(course:str = Query(None,description="The course to filter students by",example="Python")):
    data = Get_data()
    if course is None:
        return data

    filtered={}
    for student_id, info in data.items():
        if info["course"] == course:
            filtered[student_id] = info

    return filtered
#http://127.0.0.1:8000/filter?course=Python

