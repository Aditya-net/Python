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



#Sorting students based on multiple fields and order
#http://127.0.0.1:8000/sort?sort_by=marks,age,name&order=asc,dsc

SORT_FIELDS = ["marks", "age", "name"]
SORT_ORDERS = ["asc", "dsc"]
@app.get("/sort")
def sort_students(
    sort_by : str = Query(..., description="The field to sort students by", example="marks"),
    order : str = Query(..., description="The order to sort students by", example="asc")
):
    if sort_by not in SORT_FIELDS:
        raise HTTPException(
            status_code=404,
            detail=f"Invalid sort field. Allowed fields are: {', '.join(SORT_FIELDS)}"
        )
    if order not in SORT_ORDERS:
        raise HTTPException(
            status_code=404,
            detail=f"Invalid sort order. Allowed orders are: {', '.join(SORT_ORDERS)}"
        )
    data = Get_data()
    student=[]
    for student_id, info in data.items():
        info["id"]=student_id
        student.append(info)

    reverse=(order=="dsc")
    Sorted_students=sorted(student,key=lambda s: s[sort_by],reverse=reverse)
    return Sorted_students



#Pagination
#http://127.0.0.1:8000/paginate?page=1&limit=2

@app.get("/paginate")
def paginate_students(
    page: int = Query(1, ge=1,description="The page number to retrieve", example=1),
    limit: int = Query(2, ge=1,le=100,description="The number of students per page", example=10)
):
    data = Get_data()
    student=[]
    for student_id, info in data.items():
        info["id"]=student_id
        student.append(info)

    start_index = (page - 1) * limit
    end_index = start_index + limit
    paginated_students = student[start_index:end_index]

    return {
        "page": page,
        "limit": limit,
        "total_students": len(student),
        "students": paginated_students
    }

