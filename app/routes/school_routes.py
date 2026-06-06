from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.tools.school_tools import (
    fetch_oauth_client_ids,
    fetch_classes_by_school,
    fetch_subjects_by_school,
    fetch_subjects_by_school_and_class,
    fetch_terms_by_school_and_class,
    fetch_all_terms_by_school,
    fetch_teachers_by_school,
    fetch_teacher_subject_class_mapping,
    fetch_students_by_school,
    fetch_marks,
    fetch_student_rankings,
    fetch_student_marks_by_name,
    analyze_class_performance,
)


router = APIRouter(prefix="/api", tags=["School"])


class ClientRequest(BaseModel):
    client_id: str


class ClassRequest(BaseModel):
    client_id: str
    class_id: int


class MarksRequest(BaseModel):
    client_id: str
    class_id: int
    term_text: Optional[str] = ""
    subject_name: Optional[str] = "total"


class StudentMarksRequest(BaseModel):
    client_id: str
    class_id: int
    student_name: str
    term_text: Optional[str] = ""
    subject_name: Optional[str] = "total"


@router.get("/schools")
def get_schools():
    try:
        return fetch_oauth_client_ids.invoke({})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/classes")
def get_classes(req: ClientRequest):
    try:
        return fetch_classes_by_school.invoke({
            "client_id": req.client_id.strip()
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/students")
def get_students(req: ClientRequest):
    try:
        return fetch_students_by_school.invoke({
            "client_id": req.client_id.strip()
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/teachers")
def get_teachers(req: ClientRequest):
    try:
        return fetch_teachers_by_school.invoke({
            "client_id": req.client_id.strip()
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/teacher-subjects")
def get_teacher_subjects(req: ClientRequest):
    try:
        return fetch_teacher_subject_class_mapping.invoke({
            "client_id": req.client_id.strip()
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/subjects")
def get_subjects(req: ClientRequest):
    try:
        return fetch_subjects_by_school.invoke({
            "client_id": req.client_id.strip()
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/subjects-by-class")
def get_subjects_by_class(req: ClassRequest):
    try:
        return fetch_subjects_by_school_and_class.invoke({
            "client_id": req.client_id.strip(),
            "class_id": req.class_id
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/terms")
def get_terms(req: ClientRequest):
    try:
        return fetch_all_terms_by_school.invoke({
            "client_id": req.client_id.strip()
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/terms-by-class")
def get_terms_by_class(req: ClassRequest):
    try:
        return fetch_terms_by_school_and_class.invoke({
            "client_id": req.client_id.strip(),
            "class_id": req.class_id
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/marks")
def get_marks(req: MarksRequest):
    try:
        return fetch_marks.invoke({
            "client_id": req.client_id.strip(),
            "class_id": req.class_id,
            "term_text": req.term_text or "",
            "subject_name": req.subject_name or "total"
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/rankings")
def get_rankings(req: MarksRequest):
    try:
        return fetch_student_rankings.invoke({
            "client_id": req.client_id.strip(),
            "class_id": req.class_id,
            "term_text": req.term_text or "",
            "subject_name": req.subject_name or "total"
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/student-marks")
def get_student_marks(req: StudentMarksRequest):
    try:
        return fetch_student_marks_by_name.invoke({
            "client_id": req.client_id.strip(),
            "class_id": req.class_id,
            "term_text": req.term_text or "",
            "student_name": req.student_name.strip(),
            "subject_name": req.subject_name or "total"
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/class-performance")
def get_class_performance(req: MarksRequest):
    try:
        return analyze_class_performance.invoke({
            "client_id": req.client_id.strip(),
            "class_id": req.class_id,
            "term_text": req.term_text or ""
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))