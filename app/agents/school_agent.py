from app.agents.teacher_agent import teacher_agent
from app.agents.student_agent import student_agent
from app.agents.performance_agent import performance_agent
from app.agents.directory_agent import directory_agent


class SchoolAgentRouter:
    def invoke(self, state):
        messages = state.get("messages", [])

        question = ""
        if messages:
            last_message = messages[-1]

            if isinstance(last_message, tuple):
                question = last_message[1]
            else:
                question = getattr(last_message, "content", str(last_message))

        q = question.lower()

        # 1. Performance Agent FIRST
        performance_keywords = [
            "performance",
            "marks",
            "mark",
            "result",
            "score",
            "percentage",
            "rank",
            "ranking",
            "topper",
            "highest",
            "average",
            "analyze",
            "report",
        ]

        if any(word in q for word in performance_keywords):
            return performance_agent.invoke(state)

        # 2. Teacher Agent
        teacher_keywords = [
            "teacher",
            "teachers",
            "teaches",
            "teach",
            "faculty",
            "staff",
        ]

        if any(word in q for word in teacher_keywords):
            return teacher_agent.invoke(state)

        # 3. Student Agent
        student_keywords = [
            "student list",
            "all students",
            "show students",
            "enrolled students",
            "which class",
            "in which class",
            "student id",
        ]

        if any(word in q for word in student_keywords):
            return student_agent.invoke(state)

        # 4. Directory Agent
        directory_keywords = [
            "school",
            "schools",
            "class",
            "classes",
            "subject",
            "subjects",
            "term",
            "terms",
            "exam",
            "exams",
            "test",
            "tests",
        ]

        if any(word in q for word in directory_keywords):
            return directory_agent.invoke(state)

        return directory_agent.invoke(state)


school_agent = SchoolAgentRouter()