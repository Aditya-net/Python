from pydantic import BaseModel, Field, EmailStr, computed_field,field_validator

"""
STEP 1 - The Problem
A normal dictionary accepts ANYTHING. Nobody checks the data.
"""
bad_student = {
    "name"  :"",
    "age"   :"Twenty",
    "marks" :150,
    "email" :"not-an-email"
}
# print(bad_student)

"""
Step 2 - BASEMODEL + TYPE HINTS
we describe a student ONCE. Python checks every student against it.
"""
class SimpleStudent(BaseModel):  #Pydantic Model
    name:str
    age:int
    marks:int
s=SimpleStudent(name="John Doe", age='20', marks=85)
#print(s)

"""
Step 3 - FIELD() RULES
gt = greater than               lt = less than
ge = greater or equal           le = less or equal
"""

class RuledStudent(BaseModel):
    name:str = Field(...,min_length=2,max_length=50)   #...=Required field
    age:int = Field(...,ge=0,le=100)
    marks:int = Field(...,gt=0,lt=100)
    course:str = "Python"                              #Default value=python
    phone:str | None = None                            #Optional field

g = RuledStudent(name="John Doe", age=20, marks=85)
#print(g)



"""
Step 4 - EMAILSTR
checks the text really looks like an email.
"""

class EmailStudent(BaseModel):
    name:str
    email:EmailStr

v=EmailStudent(name="John Doe", email="adityawagh1348@gmail.com")
#print(v)


"""
Step 5 - FINAL STUDENT MODEL
1. field_validator  -> our OWN custom rule.
2. computed_field   -> a value Pydantic calculates for US.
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

r = Student(id="S001",
            name="aarav sharma",
            age = 21,
            course = "Python",
            marks=99,
            email="arav@gmail.com")
print(r)
#print(r.Grade)


"""
Step 6 MODEL_DUMP()
turn a model back into Python dictionary (so that we can save it later)
"""
data = r.model_dump()
#print(data)


import json
"""
Step 7 - CHECK OUR REAL DATA (students.json)
Every student in our file will go through the Student Model
"""

with open("students.json") as f:
    raw = json.load(f)
    #print(raw)

for Student_id,info in raw.items():
    s = Student(id = Student_id, **info)
    print(s.id, s.name, s.Grade, s.email)