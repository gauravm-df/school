from pydantic import BaseModel
from typing import List, Optional


class TeacherRequest(BaseModel):
    client_id: str
    subject_name: str


class MarksRequest(BaseModel):
    term_id: int
    subject_name: str


class Mark(BaseModel):
    obtained: float
    total: float


class AnalyticsRequest(BaseModel):
    marks: List[Mark]


class AnalyzeRequest(BaseModel):
    client_id: str
    subject_name: str
    class_id: Optional[int] = None
    term_id: Optional[int] = None
    question: Optional[str] = "Analyze student performance"


class ChatRequest(BaseModel):
    client_id: Optional[str] = None
    subject_name: Optional[str] = None
    class_id: Optional[int] = None
    term_id: Optional[int] = None
    message: str