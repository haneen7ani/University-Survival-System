from app.schemas.student import StudentCreate
from pydantic import ValidationError

try:
    student = StudentCreate(
        name="Mona",
        email="mona@example.com",
        password="12345678",
        program_id=1
    )

    print("Student Schema is valid!")
    print(student.model_dump())

except ValidationError as e:
    print(e)