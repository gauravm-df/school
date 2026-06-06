from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.agents.school_agent import school_agent


router = APIRouter(prefix="/api", tags=["Chat"])


class ChatRequest(BaseModel):
    message: str


def format_answer(answer):

    if isinstance(answer, str):
        return answer

    if not isinstance(answer, dict):
        return str(answer)

    if not answer.get("success", True):
        return answer.get("message", "No data found.")

    # Teachers
    if "teachers" in answer:
        teachers = answer.get("teachers", [])

        if not teachers:
            return f"No teachers found in {answer.get('school', 'school')}."

        lines = [
            f"🏫 School: {answer.get('school')}",
            f"👨‍🏫 Total Teachers: {len(teachers)}",
            ""
        ]

        for idx, teacher in enumerate(teachers, start=1):
            lines.append(
                f"{idx}. {teacher.get('teacher_name', 'Unknown Teacher')}"
            )

        return "\n".join(lines)

    # Teacher Subject Mapping
    if "mappings" in answer:
        mappings = answer.get("mappings", [])

        if not mappings:
            return "No teacher mapping found."

        lines = [
            f"🏫 School: {answer.get('school')}",
            f"📚 Total Mappings: {len(mappings)}",
            ""
        ]

        for idx, row in enumerate(mappings, start=1):
            lines.append(
                f"{idx}. {row.get('teacher_name')} → "
                f"{row.get('subject_name')} "
                f"(Class {row.get('class_id')})"
            )

        return "\n".join(lines)

    # Students
    if "students" in answer:
        students = answer.get("students", [])

        if not students:
            return "No students found."

        lines = [
            f"🏫 School: {answer.get('school')}",
            f"👨‍🎓 Total Students: {len(students)}",
            ""
        ]

        for idx, student in enumerate(students[:50], start=1):
            lines.append(
                f"{idx}. {student.get('student_name', 'Unknown Student')}"
            )

        return "\n".join(lines)

    # Classes
    if "classes" in answer:
        classes = answer.get("classes", [])

        if not classes:
            return "No classes found."

        lines = [
            f"🏫 School: {answer.get('school')}",
            f"🏛 Total Classes: {len(classes)}",
            ""
        ]

        for cls in classes:
            lines.append(
                f"• {cls.get('class_name')} (ID: {cls.get('class_id')})"
            )

        return "\n".join(lines)

    # Subjects
    if "subjects" in answer:
        subjects = answer.get("subjects", [])

        if not subjects:
            return "No subjects found."

        lines = [
            f"🏫 School: {answer.get('school')}",
            f"📚 Total Subjects: {len(subjects)}",
            ""
        ]

        for subject in subjects:
            lines.append(
                f"• {subject.get('subject_name')}"
            )

        return "\n".join(lines)

    # Terms
    if "terms" in answer:
        terms = answer.get("terms", [])

        if not terms:
            return "No terms found."

        lines = [
            f"🏫 School: {answer.get('school')}",
            f"📝 Total Terms: {len(terms)}",
            ""
        ]

        for term in terms:
            lines.append(
                f"• {term.get('term_name')} "
                f"({term.get('term_short_code')})"
            )

        return "\n".join(lines)

    # Rankings
    if "students" in answer and "subject" in answer:
        students = answer.get("students", [])

        lines = [
            f"🏆 Rankings - {answer.get('subject')}",
            ""
        ]

        for idx, student in enumerate(students[:20], start=1):
            lines.append(
                f"{idx}. {student.get('student_name')}"
            )

        return "\n".join(lines)

    # Marks
    if "marks" in answer:
        marks = answer.get("marks", [])

        if not marks:
            return "No marks found."

        lines = [
            f"📊 Subject: {answer.get('subject')}",
            f"👨‍🎓 Records: {len(marks)}",
            ""
        ]

        for mark in marks[:20]:
            lines.append(
                f"{mark.get('student_name')} - "
                f"{mark.get('obtained_marks', mark.get('obtained'))}"
            )

        return "\n".join(lines)

    return str(answer)


@router.post("/chat/")
def chat(req: ChatRequest):
    try:
        result = school_agent.invoke({
            "messages": [
                ("user", req.message)
            ]
        })

        messages = result.get("messages", [])

        if not messages:
            return {
                "success": False,
                "question": req.message,
                "answer": "No response generated."
            }

        final_msg = messages[-1]

        answer = getattr(final_msg, "content", "")

        if not answer:
            answer = str(final_msg)

        answer = format_answer(answer)

        return {
            "success": True,
            "question": req.message,
            "answer": answer
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )