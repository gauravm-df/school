from langgraph.prebuilt import create_react_agent
from app.agents.school_agent_config import llm

from app.tools.autonomous_tools import (
    show_teachers_autonomously,
    show_teacher_subject_mapping_autonomously,
)


teacher_agent = create_react_agent(
    model=llm,
    tools=[
        show_teachers_autonomously,
        show_teacher_subject_mapping_autonomously,
    ],
    prompt="""
You are a teacher information agent.

Use tools only. Never generate fake data.

Rules:
1. If user asks all teachers / total teachers / how many teachers in school:
use show_teachers_autonomously.

2. If user asks who teaches a subject:
use show_teacher_subject_mapping_autonomously.

3. If user asks teachers in a class:
use show_teacher_subject_mapping_autonomously with class_id.

Default school_name = "Dream Academy".
Never ask for client_id.
Return arranged answer.
"""
)