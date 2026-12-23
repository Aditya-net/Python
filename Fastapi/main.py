from email.policy import HTTP
from fastapi import FastAPI, HTTPException, Path , Query
import json
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field, computed_field, field_validator

app = FastAPI()
#CORS-> CROSS ORIGIN RESOURCE SHARING
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True, #allow cookies,
    allow_headers=["*"], #Authorization allow
    allow_methods=["*"]
)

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

def Save_data(data):
    with open("students.json","w") as file:
        json.dump(data,file,indent=4)
    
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
def filter_students(course:str = Query(None,description="The course to filter students by",examples=["Python"])):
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
    sort_by : str = Query(..., description="The field to sort students by", examples=["marks"]),
    order : str = Query(..., description="The order to sort students by", examples=["asc"])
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
    page: int = Query(1, ge=1,description="The page number to retrieve", examples=[1]),
    limit: int = Query(2, ge=1,le=100,description="The number of students per page", examples=[10])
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

"""
REQUEST BODY

POST -> data comes in the BODY (a JSON Object sent with the request)


When a function argument is a Pydantic Model, FastAPI reads it from the body
and validates automatically, Bad Data -> 422
"""
class Student(BaseModel):
    id: str = Field(..., examples=["S001"])
    name:str = Field(...,min_length=2,max_length=50)
    age:int = Field(...,ge=0,le=100)
    marks:int = Field(...,gt=0,lt=100)
    course:str = Field(...,max_length=20)
    phone:str | None = None
    email:EmailStr

    
#Custom Rule : Name must contain only letters and spaces
    @field_validator('name')
    @classmethod
    def CheckName(cls,value):
        if not value.replace(" ","").isalpha():
            raise ValueError("Name must contain only letters and spaces")
        return value.title()  #capitalize first letter of each word
    
    @computed_field
    @property
    def Grade(self) -> str:
        if self.marks >= 90:
            return "A"
        elif self.marks >= 80:
            return "B"
        elif self.marks >= 70:
            return "C"
        elif self.marks >= 60:
            return "D"
        else:
            return "F"
        
@app.post("/create",status_code=201)
def Create_studnt(student: Student):
    data = Get_data()
    if student.id in data:
        raise HTTPException(
            status_code=400,
            detail=f"Student with Id '{student.id}' already exists"
        )
    data[student.id] = student.model_dump(exclude={"id", "Grade"})
    Save_data(data)
    return {"message": f"Student with id {student.id} created successfully."}


class UpdateStudent(BaseModel):
    name: str | None = Field(None, min_length=2,max_length=50)
    age: int | None = Field(None, ge=0, le=100)
    marks: int | None = Field(None, gt=0, lt=100)
    course  : str | None = Field(None, max_length=50)
    marks   : int | None = Field(None, ge=0, le=100)
    email   : EmailStr | None = None

@app.put("/update/{student_id}")
def update_student(
    student_update: UpdateStudent,
    student_id: str = Path(..., description="The Id of the student", examples=["S001"])):
    data = Get_data()

    if student_id not in data:
        raise HTTPException(
            status_code=404,
            detail=f"Student with Id '{student_id}' not found"
        )
    #Step1:  The student as it is right now.
    existing = data[student_id]
    
    #STEP2 : ONLY the fields the client actually sent
    update = student_update.model_dump(exclude_unset=True)

    #STEP3: COPY the new value on the top of old one.
    for key , value in update.items():
        existing[key] = value

    #STEP4: Check the final student again
    student = Student(id=student_id, **existing)
    data[student_id] = student.model_dump(exclude=["id", "grade"])
    Save_data(data)

    return {"Message": "Student Updated Successfully", "student":student}

@app.delete("/delete/{student_id}")
def delete_student( student_id: str = Path(..., description="The Id of the student", examples=["S001"])):
    data =Get_data()
    if student_id not in data:
        raise HTTPException(
            status_code=404,
            detail=f"Student with Id '{student_id}' not found"
        )
    del data[student_id]
    Save_data(data)

    return {"Message": f"Student with Id '{student_id}' deleted successfully."}