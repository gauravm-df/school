from langgraph.prebuilt import create_react_agent
from app.agents.school_agent_config import llm

from app.tools.autonomous_tools import (
    show_schools_autonomously,
    show_classes_autonomously,
    show_subjects_autonomously,
    show_terms_autonomously,
)


directory_agent = create_react_agent(
    model=llm,
    tools=[
        show_schools_autonomously,
        show_classes_autonomously,
        show_subjects_autonomously,
        show_terms_autonomously,
    ],
    prompt="""
You are a school directory agent.

Use tools only. Never generate fake data.

Rules:
1. Schools:
use show_schools_autonomously.

2. Classes:
use show_classes_autonomously.

3. Subjects:
use show_subjects_autonomously.

4. Terms / exams / tests:
use show_terms_autonomously.

Default school_name = "Dream Academy".
Never ask for client_id.
Return arranged answer.
"""
)