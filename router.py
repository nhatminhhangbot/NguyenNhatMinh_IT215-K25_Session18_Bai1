from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .database import get_db
from . import models
from . import schemas

router = APIRouter()


@router.post("/departments", response_model=schemas.DepartmentDetailResponse, status_code=status.HTTP_201_CREATED)
def create_department(data: schemas.DepartmentCreate, db: Session = Depends(get_db)):
    department = models.Department(
        name=data.name,
        status=data.status,
        max_employees=data.max_employees
    )
    db.add(department)
    db.commit()
    db.refresh(department)
    return department


@router.get("/departments/{department_id}", response_model=schemas.DepartmentDetailResponse)
def get_department_detail(department_id: int, db: Session = Depends(get_db)):
    department = db.query(models.Department).filter(
        models.Department.id == department_id).first()

    if department is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Phòng ban không tồn tại"
        )
    return department


@router.post("/employees", response_model=schemas.EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(data: schemas.EmployeeCreate, db: Session = Depends(get_db)):
    department = db.query(models.Department).filter(
        models.Department.id == data.department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Phòng ban không tồn tại"
        )

    if department.status == "INACTIVE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phòng ban đã ngừng hoạt động"
        )

    current_count = db.query(models.Employee).filter(
        models.Employee.department_id == data.department_id).count()
    if current_count >= department.max_employees:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phòng ban đã đủ nhân viên"
        )

    duplicate_employee = db.query(models.Employee).filter(
        models.Employee.employee_code == data.employee_code).first()
    if duplicate_employee:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã nhân viên đã tồn tại"
        )

    employee = models.Employee(
        employee_code=data.employee_code,
        full_name=data.full_name,
        department_id=data.department_id
    )

    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee
