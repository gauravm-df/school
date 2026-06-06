from langgraph.prebuilt import create_react_agent
from app.agents.school_agent_config import llm

from app.tools.autonomous_tools import (
    show_marks_autonomously,
    show_student_rankings_autonomously,
    analyze_class_performance_autonomously,
    show_class_students_performance_autonomously,
)


performance_agent = create_react_agent(
    model=llm,
    tools=[
    show_marks_autonomously,
    show_student_rankings_autonomously,
    analyze_class_performance_autonomously,
    show_class_students_performance_autonomously,
    ],
    prompt="""
You are a school performance agent.

Use tools only. Never generate fake data.

Rules:
1. If user asks students performance, performance of students in class, or class students performance:
use show_class_students_performance_autonomously.

2. Class marks / result / percentage / subject marks:
use show_marks_autonomously.

3. Ranking / topper / highest scorer:
use show_student_rankings_autonomously.

4. Analyze class performance / performance report:
use analyze_class_performance_autonomously.

Default school_name = "Dream Academy".
Default subject_name = "total" if subject is missing.
Never ask for client_id.

Class extraction:
- class 1st => class_id=1
- class 2nd => class_id=2
- class 3rd => class_id=3
"""
)