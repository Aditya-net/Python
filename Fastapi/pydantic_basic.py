from pydantic import BaseModel, Field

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
print(s)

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
print(g)