from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import mysql.connector
app=FastAPI()
@app.get("/health")
def health():
    try:
        connection=get_db_connection()
        if connection.is_connected():
            connection.close()
            return {
                "status":"success",
                "message":"Mysql connected successfully"
                }
    except mysql.connection.Error as error:
        return{
            "status":"error",
            "message": str(error)
        }
class Student(BaseModel):
    name:str
    email:str
    course:str
    
@app.post("/students",status_code=201)        #create
def create_student(student: Student):
    connection=get_db_connection()
    cursor=connection.cursor()
    query="""
        insert into students(name,email,course)values(%s,%s,%s)

    """
    values=(
        student.name,
        student.email,
        student.course
    )
    cursor.execute(query,values)
    connection.commit()
    student_id = cursor.lastrowid
    cursor.close()
    connection.close()
    return{
        "message":"student created successfully",
        "student_id":student_id
    }
    
@app.get("/students")         #read
def get_students():
    connection=get_db_connection()
    cursor=connection.cursor(dictionary=True)
    query="select* from students"
    cursor.execute(query)
    students=cursor.fetchall()
    cursor.close()
    connection.close()
    return {
        "students":students
    }
    
@app.get("/students/{student_id}")      #get selected data 
def get_student(student_id:int):
    connection=get_db_connection()
    cursor=connection.cursor(dictionary=True)
    query="select* from students where id=%s"
    
    cursor.execute(query,(student_id,))
    student=cursor.fetchone()
    cursor.close()
    connection.close()  
    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    return student

@app.put("/students/{student_id}")   #update all
def update_student(student_id: int, student: Student):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        UPDATE students
        SET name=%s, email=%s, course=%s
        WHERE id=%s
    """

    values = (
        student.name,
        student.email,
        student.course,
        student_id
    )

    cursor.execute(query, values)
    connection.commit()
    updated_rows = cursor.rowcount
    cursor.close()
    connection.close()
    if updated_rows == 0:
        raise HTTPException(
                status_code=404,
                detail="Student not found"
            )
    return{
        "message": "Student updated successfully"
    }


class StudentUpdate(BaseModel):
    name: str | None = None
    email: str | None = None
    course: str | None = None


@app.patch("/students/{student_id}")
def patch_student(student_id: int, student: StudentUpdate):

    connection = get_db_connection()
    cursor = connection.cursor()

    # Check whether student exists
    cursor.execute(
        "SELECT * FROM students WHERE id=%s",
        (student_id,)
    )

    existing_student = cursor.fetchone()

    if existing_student is None:
        cursor.close()
        connection.close()

        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Update name if provided
    if student.name is not None:
        cursor.execute(
            "UPDATE students SET name=%s WHERE id=%s",
            (student.name, student_id)
        )

    # Update email if provided
    if student.email is not None:
        cursor.execute(
            "UPDATE students SET email=%s WHERE id=%s",
            (student.email, student_id)
        )

    # Update course if provided
    if student.course is not None:
        cursor.execute(
            "UPDATE students SET course=%s WHERE id=%s",
            (student.course, student_id)
        )

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Student updated successfully"
    }
    

@app.delete("/students/{student_id}")
def delete_student(student_id: int):

    connection = get_db_connection()
    cursor = connection.cursor()

    # Check whether student exists
    cursor.execute(
        "SELECT * FROM students WHERE id=%s",
        (student_id,)
    )

    existing_student = cursor.fetchone()

    if existing_student is None:
        cursor.close()
        connection.close()

        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Delete student
    cursor.execute(
        "DELETE FROM students WHERE id=%s",
        (student_id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Student deleted successfully"
    }
  
    
@app.get("/greet")
def greet():
    return{
        "result":"greet all"
         
     }

def get_db_connection():
    connection=mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="student_db"
          
    )
    return connection

    