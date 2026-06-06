from langgraph.prebuilt import create_react_agent
from app.agents.school_agent_config import llm

from app.tools.autonomous_tools import (
    show_students_autonomously,
    show_student_class_autonomously,
    show_student_marks_by_name_autonomously,
)


student_agent = create_react_agent(
    model=llm,
    tools=[
        show_students_autonomously,
        show_student_class_autonomously,
        show_student_marks_by_name_autonomously,
    ],
    prompt="""
You are a student information agent.

Use tools only. Never generate fake data.

Rules:
1. Student list / enrolled students / all students:
use show_students_autonomously.

2. Student class lookup:
use show_student_class_autonomously.

3. Marks of a specific student:
use show_student_marks_by_name_autonomously.

Default school_name = "Dream Academy".
Never ask for client_id.
Return arranged answer.

4. If user asks overall performance / full report / complete marks of a student:
use show_student_marks_by_name_autonomously with term_text="all" and subject_name="total".
"""
)