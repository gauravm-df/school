from langchain_core.tools import tool

from app.tools.school_tools import (
    analyze_class_performance,
    fetch_oauth_client_ids,
    fetch_classes_by_school,
    fetch_subjects_by_school_and_class,
    fetch_students_by_school,
    fetch_subjects_by_school,
    fetch_terms_by_school_and_class,
    fetch_all_terms_by_school,
    fetch_teachers_by_school,
    fetch_teacher_subject_class_mapping,
    fetch_marks,
    fetch_student_rankings,
    fetch_student_marks_by_name,
    fetch_student_class_by_id,
    fetch_student_marks_by_name_and_class,
    fetch_teacher_subject_class_mapping,
    fetch_class_students_performance,
    fetch_students_by_school_and_class,
    
)


def normalize(text: str):
    return str(text or "").lower().replace(" ", "").replace("-", "").strip()


def match_school(school_name: str = ""):
    schools = fetch_oauth_client_ids.invoke({})

    if not school_name:
        school_name = "Dream Academy"

    user_school = normalize(school_name)

    aliases = {
        "dreamacademy": "dreamacademyschool",
        "dreamacademyschool": "dreamacademyschool",
        "dream": "dreamacademyschool",

        "vindhya": "vindhyaschool",
        "vindhyaschool": "vindhyaschool",

        "venkat": "venkatschool",
        "venkatschool": "venkatschool",

        "tarang": "tarangschool",
        "tarangschool": "tarangschool",

        "test": "test",
        "testschool": "test",
    }

    if user_school in aliases:
        user_school = aliases[user_school]

    best_match = None

    for school in schools:
        db_name = normalize(school.get("name", ""))
        db_client = normalize(school.get("client_id", ""))

        if (
            user_school == db_name
            or user_school in db_name
            or db_name in user_school
            or user_school in db_client
        ):
            best_match = school
            break

    return best_match, schools
def match_subject(client_id: str, subject_name: str):
    subjects = fetch_subjects_by_school.invoke({"client_id": client_id})

    for subject in subjects:
        db_subject = subject.get("subject_name", "")
        if normalize(subject_name) in normalize(db_subject):
            return subject, subjects

    return None, subjects


@tool
def show_schools_autonomously():
    """Show all schools available in the system."""
    schools = fetch_oauth_client_ids.invoke({})
    return {
        "success": True,
        "total_schools": len(schools),
        "schools": schools
    }
@tool
def show_students_by_class_autonomously(
    school_name: str = "Dream Academy",
    class_id: int = 1,
    student_name: str = ""
):
    """Fetch students of a particular class or details of a student in that class."""

    school, all_schools = match_school(school_name)

    if not school:
        return {
            "success": False,
            "message": "School not found",
            "available_schools": all_schools
        }

    students = fetch_students_by_school_and_class.invoke({
        "client_id": school["client_id"],
        "class_id": int(class_id),
        "student_name": student_name
    })

    return {
        "success": bool(students),
        "school": school["name"],
        "client_id": school["client_id"],
        "class_id": int(class_id),
        "student_name": student_name,
        "total_students": len(students),
        "students": students
    }
@tool
def show_classes_autonomously(school_name: str = "Dream Academy"):
    """Fetch all classes for a school."""
    school, all_schools = match_school(school_name)

    if not school:
        return {"success": False, "message": "School not found", "available_schools": all_schools}

    classes = fetch_classes_by_school.invoke({"client_id": school["client_id"]})

    return {
        "success": True,
        "school": school["name"],
        "client_id": school["client_id"],
        "total_classes": len(classes),
        "classes": classes
    }


@tool
def show_subjects_autonomously(school_name: str = "Dream Academy", class_id: int = 0):
    """Fetch subjects of a school or class."""
    school, all_schools = match_school(school_name)

    if not school:
        return {"success": False, "message": "School not found", "available_schools": all_schools}

    if class_id and int(class_id) > 0:
        subjects = fetch_subjects_by_school_and_class.invoke({
            "client_id": school["client_id"],
            "class_id": int(class_id)
        })
    else:
        subjects = fetch_subjects_by_school.invoke({
            "client_id": school["client_id"]
        })

    return {
        "success": True,
        "school": school["name"],
        "client_id": school["client_id"],
        "class_id": int(class_id),
        "total_subjects": len(subjects),
        "subjects": subjects
    }


@tool
def show_students_autonomously(school_name: str = "Dream Academy"):
    """Fetch all enrolled students of a school."""
    school, all_schools = match_school(school_name)

    if not school:
        return {"success": False, "message": "School not found", "available_schools": all_schools}

    students = fetch_students_by_school.invoke({"client_id": school["client_id"]})

    return {
        "success": True,
        "school": school["name"],
        "client_id": school["client_id"],
        "total_students": len(students),
        "students": students
    }
@tool
def show_class_students_performance_autonomously(
    school_name: str = "Dream Academy",
    class_id: int = 1,
    subject_name: str = "total",
    term_text: str = ""
):
    """Fetch performance of all students enrolled in a particular class."""

    school, all_schools = match_school(school_name)

    if not school:
        return {
            "success": False,
            "message": "School not found",
            "available_schools": all_schools
        }

    response = fetch_class_students_performance.invoke({
        "client_id": school["client_id"],
        "class_id": int(class_id),
        "subject_name": subject_name,
        "term_text": term_text
    })

    response["school"] = school["name"]
    return response

@tool
def show_terms_autonomously(school_name: str = "Dream Academy", class_id: int = 0):
    """Fetch terms of school or class."""
    school, all_schools = match_school(school_name)

    if not school:
        return {"success": False, "message": "School not found", "available_schools": all_schools}

    if class_id and int(class_id) > 0:
        terms = fetch_terms_by_school_and_class.invoke({
            "client_id": school["client_id"],
            "class_id": int(class_id)
        })
    else:
        terms = fetch_all_terms_by_school.invoke({
            "client_id": school["client_id"]
        })

    return {
        "success": True,
        "school": school["name"],
        "client_id": school["client_id"],
        "total_terms": len(terms),
        "terms": terms
    }


@tool
def show_teachers_autonomously(school_name: str = "Dream Academy"):
    """Fetch all teachers of a school."""
    school, all_schools = match_school(school_name)

    if not school:
        return {"success": False, "message": "School not found", "available_schools": all_schools}

    teachers = fetch_teachers_by_school.invoke({"client_id": school["client_id"]})

    return {
        "success": True,
        "school": school["name"],
        "client_id": school["client_id"],
        "total_teachers": len(teachers),
        "teachers": teachers
    }


# NOTE: The original file contained a duplicate definition of `match_school` and a malformed line
# `return best_match, schools@tool` which caused a syntax error. The correct implementation is
# already defined earlier in the file (around line 30). Therefore, we remove the duplicate
# definition entirely.
@tool
def show_marks_autonomously(
    school_name: str = "Dream Academy",
    class_id: int = 1,
    subject_name: str = "total",
    term_text: str = ""
):
    """Fetch class marks."""
    school, all_schools = match_school(school_name)

    if not school:
        return {"success": False, "message": "School not found", "available_schools": all_schools}

    response = fetch_marks.invoke({
        "client_id": school["client_id"],
        "class_id": int(class_id),
        "term_text": term_text,
        "subject_name": subject_name
    })

    response["school"] = school["name"]
    return response


@tool
def show_student_rankings_autonomously(
    school_name: str = "Dream Academy",
    class_id: int = 1,
    subject_name: str = "total",
    term_text: str = ""
):
    """Show rankings for class or subject."""
    school, all_schools = match_school(school_name)

    if not school:
        return {"success": False, "message": "School not found", "available_schools": all_schools}

    response = fetch_student_rankings.invoke({
        "client_id": school["client_id"],
        "class_id": int(class_id),
        "term_text": term_text,
        "subject_name": subject_name
    })

    response["school"] = school["name"]
    return response


@tool
def show_student_marks_by_name_autonomously(
    school_name: str = "Dream Academy",
    class_id: int = 1,
    student_name: str = "",
    subject_name: str = "total",
    term_text: str = ""
):
    """Fetch marks or overall performance for a specific student enrolled in a class."""

    print("DEBUG STUDENT MARKS TOOL")
    print("school_name:", school_name)
    print("class_id:", class_id)
    print("student_name:", student_name)
    print("subject_name:", subject_name)
    print("term_text:", term_text)

    school, all_schools = match_school(school_name)

    if not school:
        return {
            "success": False,
            "message": "School not found",
            "available_schools": all_schools
        }

    response = fetch_student_marks_by_name_and_class.invoke({
        "client_id": school["client_id"],
        "class_id": int(class_id or 1),
        "student_name": student_name,
        "subject_name": subject_name,
        "term_text": term_text
    })

    response["school"] = school["name"]
    return response

@tool
def show_student_class_autonomously(
    school_name: str = "Dream Academy",
    student_id: int = 0
):
    """Find class of a student."""
    school, all_schools = match_school(school_name)

    if not school:
        return {"success": False, "message": "School not found", "available_schools": all_schools}

    data = fetch_student_class_by_id.invoke({
        "client_id": school["client_id"],
        "student_id": int(student_id)
    })

    return {
        "success": bool(data),
        "school": school["name"],
        "client_id": school["client_id"],
        "student_id": int(student_id),
        "classes": data
    }


@tool
def analyze_class_performance_autonomously(
    school_name: str = "Dream Academy",
    class_id: int = 1,
    term_text: str = ""
):
    """Analyze class performance."""
    school, all_schools = match_school(school_name)

    if not school:
        return {"success": False, "message": "School not found", "available_schools": all_schools}

    response = analyze_class_performance.invoke({
        "client_id": school["client_id"],
        "class_id": int(class_id),
        "term_text": term_text
    })

    response["school"] = school["name"]
    return response

@tool
def show_teacher_subject_mapping_autonomously(
    school_name: str = "Dream Academy",
    subject_name: str = "",
    class_id: int = 0
):
    """Fetch teacher-subject-class mapping autonomously."""
    school, all_schools = match_school(school_name)

    if not school:
        return {
            "success": False,
            "message": "School not found",
            "available_schools": all_schools
        }

    mapping = fetch_teacher_subject_class_mapping.invoke({
        "client_id": school["client_id"],
        "subject_name": subject_name,
        "class_id": int(class_id or 0)
    })

    return {
        "success": True,
        "school": school["name"],
        "client_id": school["client_id"],
        "subject_name": subject_name,
        "class_id": int(class_id or 0),
        "total_mappings": len(mapping),
        "mappings": mapping
    }