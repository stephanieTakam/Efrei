import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "university.settings")
django.setup()

from students.models import Student
from fastapi import FastAPI, HTTPException
from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict
from fastapi import FastAPI, HTTPException, Response

app = FastAPI(title="universityapi")

class StudentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=150)
    date_of_birth: date | None = None
    sexe: Literal["F", "M"]

class StudentUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str | None = Field(default=None, min_length=1,
    max_length=150)
    date_of_birth: date | None = None
    sexe: Literal["F", "M"] | None = None
    
@app.get("/")
def root():
    return {"message": "Hello World"}


@app.get("/students")
def get_students():
    students = Student.objects.order_by("id").values()
    return list(students)


def student_data(student):
    return {
        "id": student.id,
        "name": student.name,
        "date_of_birth": student.date_of_birth,
        "sexe": student.sexe
    }


def find_student(student_id):
    try:
        return Student.objects.get(id=student_id)
    except Student.DoesNotExist:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )


@app.get("/students/{student_id}")
def get_student(student_id: int):
    return student_data(find_student(student_id))

@app.post("/students", status_code=201)
def create_student(data: StudentCreate):
    student = Student(name=data.name,
    date_of_birth=data.date_of_birth,
    sexe=data.sexe)
    student.save()
    return student_data(student)

@app.put("/students/{student_id}")
def update_student(student_id: int, data: StudentCreate):
    student = find_student(student_id)
    student.name = data.name
    student.date_of_birth = data.date_of_birth
    student.sexe = data.sexe
    student.save()
    return student_data(student)

@app.patch("/students/{student_id}")
def patch_student(student_id: int, data: StudentUpdate):
    student = find_student(student_id)
    changes = data.model_dump(exclude_unset=True)
    for key in ("name", "sexe"):
        if key in changes and changes[key] is None:
            raise HTTPException(status_code=422,
            detail=f"{key} cannot be null")
        for key, value in changes.items():
            setattr(student, key, value)
            if changes:
                student.save(update_fields=list(changes))
                return student_data(student)
            
@app.delete("/students/{student_id}", status_code=204)
def delete_student(student_id: int):
    student = find_student(student_id)
    student.delete()
    return Response(status_code=204)