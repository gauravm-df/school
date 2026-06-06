from decimal import Decimal
from langchain_core.tools import tool
from app.tools.db import get_conn


def clean_value(value):
    if isinstance(value, Decimal):
        return float(value)
    return value


def run_query(query: str, params: tuple = ()):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(query, params)

    if cur.description:
        cols = [desc[0] for desc in cur.description]
        rows = cur.fetchall()
        result = [
            {col: clean_value(value) for col, value in zip(cols, row)}
            for row in rows
        ]
    else:
        conn.commit()
        result = []

    cur.close()
    conn.close()
    return result


def normalize(text: str):
    return str(text or "").lower().replace(" ", "").replace("-", "").strip()


@tool
def fetch_oauth_client_ids():
    """Fetch all schools with client IDs."""
    rows = run_query('SELECT "clientId" FROM public."OAuthClient" ORDER BY "clientId";')

    schools = []
    for row in rows:
        cid = row["clientId"]
        parts = cid.split("-")
        name = parts[-2] if len(parts) > 2 else cid
        schools.append({
            "name": name,
            "client_id": cid,
            "id": cid
        })

    return schools


@tool
def fetch_classes_by_school(client_id: str):
    """Fetch all classes for a school."""
    query = """
        SELECT
            "id" AS class_id,
            "class_name",
            "description",
            "clientId",
            "isDeleted"
        FROM public."ClassInfo"
        WHERE "clientId" = %s
          AND COALESCE("isDeleted", false) = false
        ORDER BY "id";
    """
    return run_query(query, (client_id,))


@tool
def fetch_students_by_school(client_id: str):
    """Fetch all students of a school."""
    query = """
        SELECT
            "id" AS student_id,
            "firstName",
            "lastName",
            CONCAT("firstName", ' ', "lastName") AS student_name,
            "email",
            "mobileno",
            "role"::text,
            "clientId"
        FROM public."UserInfo"
        WHERE "clientId" = %s
          AND "role"::text ILIKE 'student'
        ORDER BY "firstName", "lastName", "id";
    """
    return run_query(query, (client_id,))


@tool
def fetch_teachers_by_school(client_id: str):
    """Fetch all teachers of a school."""
    query = """
        SELECT DISTINCT
            u."id" AS teacher_id,
            u."firstName",
            u."lastName",
            CONCAT(u."firstName", ' ', u."lastName") AS teacher_name,
            u."email",
            u."mobileno",
            u."role"::text,
            u."clientId"
        FROM public."UserInfo" u
        LEFT JOIN public."TeacherAcademicHistory" tah
            ON tah."teacherId" = u."id"
        LEFT JOIN public."Subjects" s
            ON s."id" = tah."subjectId"
        LEFT JOIN public."Classes" c
            ON c."teacherId" = u."id"
        WHERE (
                u."clientId" = %s
                OR s."clientId" = %s
                OR c."clientId" = %s
              )
          AND (
                u."role"::text ILIKE 'teacher'
                OR u."role"::text ILIKE 'staff'
                OR tah."teacherId" IS NOT NULL
              )
        ORDER BY teacher_name, u."id";
    """
    return run_query(query, (client_id, client_id, client_id))

@tool
def fetch_subjects_by_school(client_id: str):
    """Fetch all subjects of a school."""
    query = """
        SELECT
            "id" AS subject_id,
            "subject_name",
            "clientId",
            "classId"
        FROM public."Subjects"
        WHERE "clientId" = %s
        ORDER BY "id";
    """
    return run_query(query, (client_id,))

@tool
def fetch_student_marks_by_name_and_class(
    client_id: str,
    class_id: int,
    student_name: str = "",
    term_text: str = "",
    subject_name: str = "total"
):
    """Fetch marks of a particular student enrolled in a particular class."""

    if not student_name or len(student_name.strip()) < 2:
        return {
            "success": False,
            "message": "Student name is required",
            "marks": []
        }

    student_query = """
        SELECT DISTINCT
            u."id" AS student_id,
            CONCAT(u."firstName", ' ', u."lastName") AS student_name,
            u."email",
            u."role"::text,
            ce."classId" AS class_id,
            ci."class_name",
            ce."sectionId" AS section_id
        FROM public."UserInfo" u
        JOIN public."ClassEnrollments" ce
            ON ce."studentId" = u."id"
           AND ce."clientId" = u."clientId"
        LEFT JOIN public."ClassInfo" ci
            ON ci."id" = ce."classId"
           AND ci."clientId" = ce."clientId"
        WHERE u."clientId" = %s
          AND u."role"::text ILIKE 'student'
          AND ce."classId" = %s
          AND LOWER(CONCAT(u."firstName", ' ', u."lastName")) ILIKE LOWER(%s)
        ORDER BY u."id";
    """

    students = run_query(
        student_query,
        (
            client_id,
            int(class_id),
            f"%{student_name.strip()}%"
        )
    )

    if not students:
        return {
            "success": False,
            "message": f"No student named '{student_name}' found in class {class_id}.",
            "marks": []
        }

    term_clean = normalize(term_text)

    if term_clean in [
        "all",
        "allterms",
        "allavailableterms",
        "complete",
        "completemarks",
        "full",
        "fullreport",
        "overall",
        "overallperformance",
        "overallreport",
        "allexams",
        "allexammarks"
    ]:
        terms = fetch_terms_by_school_and_class.invoke({
            "client_id": client_id,
            "class_id": int(class_id)
        })
    elif term_clean:
        term = resolve_term.invoke({
            "client_id": client_id,
            "class_id": int(class_id),
            "term_text": term_text
        })
        terms = [term] if term else []
    else:
        term = resolve_term.invoke({
            "client_id": client_id,
            "class_id": int(class_id),
            "term_text": ""
        })
        terms = [term] if term else []

    if not terms:
        return {
            "success": False,
            "message": "No term found for this class.",
            "marks": []
        }

    results = []
    subject_key = normalize(subject_name)

    for student in students:
        for term in terms:
            rows = run_query(
                """
                SELECT
                    r."id" AS result_id,
                    r."student_id",
                    r."client_id",
                    r."session_id",
                    r."term_id",
                    r."total_marks",
                    r."obtained_marks",
                    r."percentage",
                    r."result_status",
                    r."result_json"
                FROM public."StudentExamResults" r
                WHERE r."client_id" = %s
                  AND r."student_id" = %s
                  AND r."term_id" = %s
                ORDER BY r."id";
                """,
                (
                    client_id,
                    student["student_id"],
                    term["term_id"]
                )
            )

            for row in rows:
                if subject_key in ["total", "overall", "all", ""]:
                    results.append({
                        "result_id": row["result_id"],
                        "student_id": student["student_id"],
                        "student_name": student["student_name"],
                        "email": student["email"],
                        "class_id": student["class_id"],
                        "class_name": student["class_name"],
                        "section_id": student["section_id"],
                        "term_id": term["term_id"],
                        "term_name": term["term_name"],
                        "term_short_code": term.get("term_short_code"),
                        "total_marks": row["total_marks"],
                        "obtained_marks": row["obtained_marks"],
                        "percentage": row["percentage"],
                        "result_status": row["result_status"],
                    })
                else:
                    subjects = (row["result_json"] or {}).get("subjects", {})

                    for db_subject, data in subjects.items():
                        if normalize(db_subject) == subject_key or subject_key in normalize(db_subject):
                            results.append({
                                "result_id": row["result_id"],
                                "student_id": student["student_id"],
                                "student_name": student["student_name"],
                                "email": student["email"],
                                "class_id": student["class_id"],
                                "class_name": student["class_name"],
                                "section_id": student["section_id"],
                                "term_id": term["term_id"],
                                "term_name": term["term_name"],
                                "term_short_code": term.get("term_short_code"),
                                "subject": db_subject,
                                "obtained": clean_value(data.get("obtained")),
                                "total": clean_value(data.get("total")),
                                "subjectId": data.get("subjectId"),
                            })

    return {
        "success": bool(results),
        "client_id": client_id,
        "class_id": int(class_id),
        "student_query": student_name,
        "subject": subject_name,
        "searched_terms": terms,
        "marks": results
    }

@tool
def fetch_class_students_performance(
    client_id: str,
    class_id: int,
    term_text: str = "",
    subject_name: str = "total"
):
    """Fetch performance of all students enrolled in a particular class."""

    students_query = """
        SELECT DISTINCT
            u."id" AS student_id,
            CONCAT(u."firstName", ' ', u."lastName") AS student_name,
            u."email",
            u."role"::text,
            ce."classId" AS class_id,
            ci."class_name",
            ce."sectionId" AS section_id
        FROM public."ClassEnrollments" ce
        JOIN public."UserInfo" u
            ON u."id" = ce."studentId"
           AND u."clientId" = ce."clientId"
        LEFT JOIN public."ClassInfo" ci
            ON ci."id" = ce."classId"
           AND ci."clientId" = ce."clientId"
        WHERE ce."clientId" = %s
          AND ce."classId" = %s
          AND u."role"::text ILIKE 'student'
        ORDER BY student_name;
    """

    students = run_query(students_query, (client_id, int(class_id)))

    if not students:
        return {
            "success": False,
            "message": f"No students enrolled in class {class_id}.",
            "marks": []
        }

    results = []
    subject_key = normalize(subject_name)

    for student in students:
        marks_rows = run_query(
            """
            SELECT
                r."id" AS result_id,
                r."student_id",
                r."client_id",
                r."session_id",
                r."term_id",
                r."total_marks",
                r."obtained_marks",
                r."percentage",
                r."result_status",
                r."result_json"
            FROM public."StudentExamResults" r
            WHERE r."client_id" = %s
              AND r."student_id" = %s
            ORDER BY r."id" DESC;
            """,
            (
                client_id,
                student["student_id"]
            )
        )

        if not marks_rows:
            results.append({
                "student_id": student["student_id"],
                "student_name": student["student_name"],
                "email": student["email"],
                "class_id": student["class_id"],
                "class_name": student["class_name"],
                "section_id": student["section_id"],
                "message": "Student is enrolled, but no marks found."
            })
            continue

        for row in marks_rows:
            if subject_key in ["total", "overall", "all", ""]:
                results.append({
                    "result_id": row["result_id"],
                    "student_id": student["student_id"],
                    "student_name": student["student_name"],
                    "email": student["email"],
                    "class_id": student["class_id"],
                    "class_name": student["class_name"],
                    "section_id": student["section_id"],
                    "term_id": row["term_id"],
                    "total_marks": row["total_marks"],
                    "obtained_marks": row["obtained_marks"],
                    "percentage": row["percentage"],
                    "result_status": row["result_status"],
                })

            else:
                subjects = (row["result_json"] or {}).get("subjects", {})

                for db_subject, data in subjects.items():
                    if normalize(db_subject) == subject_key or subject_key in normalize(db_subject):
                        results.append({
                            "result_id": row["result_id"],
                            "student_id": student["student_id"],
                            "student_name": student["student_name"],
                            "email": student["email"],
                            "class_id": student["class_id"],
                            "class_name": student["class_name"],
                            "section_id": student["section_id"],
                            "term_id": row["term_id"],
                            "subject": db_subject,
                            "obtained": clean_value(data.get("obtained")),
                            "total": clean_value(data.get("total")),
                            "subjectId": data.get("subjectId"),
                        })

    percentages = [
        float(r.get("percentage") or 0)
        for r in results
        if r.get("percentage") is not None
    ]

    return {
        "success": True,
        "client_id": client_id,
        "class_id": int(class_id),
        "subject": subject_name,
        "total_enrolled_students": len(students),
        "total_records": len(results),
        "average_percentage": round(sum(percentages) / len(percentages), 2) if percentages else 0,
        "marks": results
    }
@tool
def fetch_students_by_school_and_class(
    client_id: str,
    class_id: int,
    student_name: str = ""
):
    """Fetch students enrolled in a particular class. Can also search student by name."""

    name_filter = student_name.strip()

    query = """
        SELECT DISTINCT
            u."id" AS student_id,
            u."firstName",
            u."lastName",
            CONCAT(u."firstName", ' ', u."lastName") AS student_name,
            u."email",
            u."mobileno",
            u."role"::text AS role,
            ce."classId" AS class_id,
            ci."class_name",
            ce."sectionId" AS section_id,
            u."clientId" AS client_id
        FROM public."ClassEnrollments" ce
        JOIN public."UserInfo" u
            ON u."id" = ce."studentId"
           AND u."clientId" = ce."clientId"
        LEFT JOIN public."ClassInfo" ci
            ON ci."id" = ce."classId"
           AND ci."clientId" = ce."clientId"
        WHERE ce."clientId" = %s
          AND ce."classId" = %s
          AND u."role"::text ILIKE 'student'
          AND (
                %s = ''
                OR CONCAT(u."firstName", ' ', u."lastName") ILIKE %s
                OR u."firstName" ILIKE %s
                OR u."lastName" ILIKE %s
              )
        ORDER BY
            ce."classId" ASC,
            ce."sectionId" ASC,
            u."firstName" ASC,
            u."lastName" ASC,
            u."id" ASC;
    """

    rows = run_query(
        query,
        (
            client_id,
            int(class_id),
            name_filter,
            f"%{name_filter}%",
            f"%{name_filter}%",
            f"%{name_filter}%"
        )
    )

    return rows


@tool
def fetch_subjects_by_school_and_class(client_id: str, class_id: int):
    """
    Fetch subjects taught in a class.

    Handles both cases:
    1. Subjects.classId is available.
    2. class is written inside subject_name like 'Class 2 Maths'.
    """
    query = """
        SELECT DISTINCT
            "id" AS subject_id,
            "subject_name",
            "clientId",
            "classId"
        FROM public."Subjects"
        WHERE "clientId" = %s
          AND (
                "classId" = %s
                OR LOWER("subject_name") LIKE LOWER(%s)
                OR LOWER("subject_name") LIKE LOWER(%s)
              )
        ORDER BY "subject_name";
    """

    return run_query(
        query,
        (
            client_id,
            class_id,
            f"%class {class_id}%",
            f"%class {class_id}st%"
        )
    )


@tool
def fetch_terms_by_school_and_class(client_id: str, class_id: int):
    """Fetch terms for a school and class_id."""
    query = """
        SELECT
            "id" AS term_id,
            "class_id",
            "term_name",
            "term_short_code",
            "start_date",
            "end_date",
            "session_id",
            "client_id"
        FROM public."ClassSectionTerms"
        WHERE "client_id" = %s
          AND "class_id" = %s
        ORDER BY "start_date", "id";
    """
    return run_query(query, (client_id, class_id))


@tool
def fetch_all_terms_by_school(client_id: str):
    """Fetch all terms of a school."""
    query = """
        SELECT
            "id" AS term_id,
            "class_id",
            "term_name",
            "term_short_code",
            "start_date",
            "end_date",
            "session_id",
            "client_id"
        FROM public."ClassSectionTerms"
        WHERE "client_id" = %s
        ORDER BY "class_id", "start_date", "id";
    """
    return run_query(query, (client_id,))


@tool
def resolve_term(client_id: str, class_id: int, term_text: str = ""):
    """Resolve correct term_id from ClassSectionTerms."""
    terms = fetch_terms_by_school_and_class.invoke({
        "client_id": client_id,
        "class_id": class_id
    })

    if not terms:
        return None

    term_clean = normalize(term_text)

    if term_clean:
        for term in terms:
            term_id = str(term.get("term_id", ""))
            term_name = normalize(term.get("term_name", ""))
            term_code = normalize(term.get("term_short_code", ""))

            if (
                term_clean == term_id
                or term_clean == term_name
                or term_clean == term_code
                or term_clean in term_name
                or term_clean in term_code
            ):
                return term

    return terms[-1]


@tool
def fetch_marks(
    client_id: str,
    class_id: int,
    term_text: str = "",
    subject_name: str = "total"
):
    """Fetch class marks for latest/specific term."""
    term = resolve_term.invoke({
        "client_id": client_id,
        "class_id": class_id,
        "term_text": term_text
    })

    if not term:
        return {
            "success": False,
            "message": "No term found",
            "marks": []
        }

    query = """
        SELECT
            r."id" AS result_id,
            r."student_id",
            CONCAT(u."firstName", ' ', u."lastName") AS student_name,
            u."email",
            r."client_id",
            r."session_id",
            r."term_id",
            r."total_marks",
            r."obtained_marks",
            r."percentage",
            r."result_status",
            r."result_json"
        FROM public."StudentExamResults" r
        JOIN public."UserInfo" u
            ON u."id" = r."student_id"
        WHERE r."client_id" = %s
          AND r."term_id" = %s
          AND u."clientId" = %s
          AND u."role"::text ILIKE 'student'
        ORDER BY r."id";
    """

    rows = run_query(query, (client_id, term["term_id"], client_id))
    subject_key = normalize(subject_name)

    marks = []

    for row in rows:
        if subject_key in ["total", "overall", "all", ""]:
            marks.append({
                "result_id": row["result_id"],
                "student_id": row["student_id"],
                "student_name": row["student_name"],
                "email": row["email"],
                "total_marks": row["total_marks"],
                "obtained_marks": row["obtained_marks"],
                "percentage": row["percentage"],
                "result_status": row["result_status"],
            })
        else:
            subjects = (row["result_json"] or {}).get("subjects", {})
            for db_subject, data in subjects.items():
                if normalize(db_subject) == subject_key or subject_key in normalize(db_subject):
                    marks.append({
                        "result_id": row["result_id"],
                        "student_id": row["student_id"],
                        "student_name": row["student_name"],
                        "email": row["email"],
                        "subject": db_subject,
                        "obtained": clean_value(data.get("obtained")),
                        "total": clean_value(data.get("total")),
                        "subjectId": data.get("subjectId"),
                    })

    return {
        "success": bool(marks),
        "client_id": client_id,
        "class_id": class_id,
        "term_id": term["term_id"],
        "term_name": term["term_name"],
        "term_short_code": term.get("term_short_code"),
        "subject": subject_name,
        "marks": marks
    }


@tool
def fetch_student_rankings(
    client_id: str,
    class_id: int,
    term_text: str = "",
    subject_name: str = "total"
):
    """Fetch ranked students by overall or subject marks."""
    response = fetch_marks.invoke({
        "client_id": client_id,
        "class_id": class_id,
        "term_text": term_text,
        "subject_name": subject_name
    })

    if not response.get("success"):
        return response

    data = response.get("marks", [])

    if normalize(subject_name) in ["total", "overall", "all", ""]:
        ranked = sorted(data, key=lambda x: x.get("obtained_marks") or 0, reverse=True)
    else:
        ranked = sorted(data, key=lambda x: x.get("obtained") or 0, reverse=True)

    response["students"] = ranked
    response.pop("marks", None)
    return response


@tool
def fetch_student_marks_by_name(
    client_id: str,
    class_id: int,
    term_text: str = "",
    student_name: str = "",
    subject_name: str = "total"
):
    """Fetch marks for one exact student by name."""
    if not student_name or len(student_name.strip()) < 2:
        return {
            "success": False,
            "message": "Student name is required",
            "marks": []
        }

    student_query = """
        SELECT
            "id" AS student_id,
            "firstName",
            "lastName",
            CONCAT("firstName", ' ', "lastName") AS student_name,
            "email"
        FROM public."UserInfo"
        WHERE "clientId" = %s
          AND "role"::text ILIKE 'student'
          AND LOWER(CONCAT("firstName", ' ', "lastName")) = LOWER(%s)
        ORDER BY "id";
    """

    students = run_query(student_query, (client_id, student_name.strip()))

    if not students:
        return {
            "success": False,
            "message": f"Student not found: {student_name}",
            "marks": []
        }

    term_clean = normalize(term_text)

    if term_clean in [
        "all",
        "allterms",
        "allavailableterms",
        "complete",
        "completemarks",
        "full",
        "fullreport",
        "overallreport",
        "allexams",
        "allexammarks"
    ]:
        terms = fetch_terms_by_school_and_class.invoke({
            "client_id": client_id,
            "class_id": class_id
        })
    elif term_clean:
        term = resolve_term.invoke({
            "client_id": client_id,
            "class_id": class_id,
            "term_text": term_text
        })
        terms = [term] if term else []
    else:
        term = resolve_term.invoke({
            "client_id": client_id,
            "class_id": class_id,
            "term_text": ""
        })
        terms = [term] if term else []

    if not terms:
        return {
            "success": False,
            "message": "No term found",
            "marks": []
        }

    results = []
    subject_key = normalize(subject_name)

    for student in students:
        for term in terms:
            rows = run_query(
                """
                SELECT
                    "id" AS result_id,
                    "student_id",
                    "term_id",
                    "total_marks",
                    "obtained_marks",
                    "percentage",
                    "result_status",
                    "result_json"
                FROM public."StudentExamResults"
                WHERE "client_id" = %s
                  AND "term_id" = %s
                  AND "student_id" = %s
                ORDER BY "id";
                """,
                (client_id, term["term_id"], student["student_id"])
            )

            for row in rows:
                if subject_key in ["total", "overall", "all", ""]:
                    results.append({
                        "result_id": row["result_id"],
                        "student_id": student["student_id"],
                        "student_name": student["student_name"],
                        "email": student["email"],
                        "term_id": term["term_id"],
                        "term_name": term["term_name"],
                        "term_short_code": term.get("term_short_code"),
                        "total_marks": row["total_marks"],
                        "obtained_marks": row["obtained_marks"],
                        "percentage": row["percentage"],
                        "result_status": row["result_status"],
                    })
                else:
                    subjects = (row["result_json"] or {}).get("subjects", {})
                    for db_subject, data in subjects.items():
                        if normalize(db_subject) == subject_key or subject_key in normalize(db_subject):
                            results.append({
                                "result_id": row["result_id"],
                                "student_id": student["student_id"],
                                "student_name": student["student_name"],
                                "email": student["email"],
                                "term_id": term["term_id"],
                                "term_name": term["term_name"],
                                "term_short_code": term.get("term_short_code"),
                                "subject": db_subject,
                                "obtained": clean_value(data.get("obtained")),
                                "total": clean_value(data.get("total")),
                                "subjectId": data.get("subjectId"),
                            })

    return {
        "success": bool(results),
        "client_id": client_id,
        "class_id": class_id,
        "student_query": student_name,
        "subject": subject_name,
        "searched_terms": terms,
        "marks": results
    }


@tool
def fetch_student_class_by_id(client_id: str, student_id: int):
    """Find class of student using exam results and ClassSectionTerms."""
    query = """
        SELECT DISTINCT
            r."student_id",
            CONCAT(u."firstName", ' ', u."lastName") AS student_name,
            r."client_id",
            t."class_id",
            ci."class_name",
            r."session_id"
        FROM public."StudentExamResults" r
        JOIN public."UserInfo" u
            ON u."id" = r."student_id"
        JOIN public."ClassSectionTerms" t
            ON t."id" = r."term_id"
           AND t."client_id" = r."client_id"
        LEFT JOIN public."ClassInfo" ci
            ON ci."id" = t."class_id"
           AND ci."clientId" = r."client_id"
        WHERE r."client_id" = %s
          AND r."student_id" = %s
          AND u."role"::text ILIKE 'student'
        ORDER BY t."class_id";
    """
    return run_query(query, (client_id, student_id))


@tool
def fetch_teacher_subject_class_mapping(
    client_id: str,
    subject_name: str = "",
    class_id: int = 0
):
    """
    Fetch teacher-subject-class mapping for any school.

    Supports:
    - all teachers with subjects
    - teachers by subject
    - teachers by class
    - teachers by subject + class
    """

    subject_filter = subject_name.strip()

    query = """
        SELECT DISTINCT
            tah."teacherId" AS teacher_id,
            CONCAT(u."firstName", ' ', u."lastName") AS teacher_name,
            tah."classId" AS class_id,
            ci."class_name",
            tah."subjectId" AS subject_id,
            s."subject_name",
            tah."sessionId" AS session_id,
            u."clientId" AS teacher_client_id,
            s."clientId" AS subject_client_id,
            c."clientId" AS class_client_id
        FROM public."TeacherAcademicHistory" tah
        JOIN public."UserInfo" u
            ON u."id" = tah."teacherId"
        LEFT JOIN public."Subjects" s
            ON s."id" = tah."subjectId"
        LEFT JOIN public."Classes" c
            ON c."teacherId" = tah."teacherId"
           AND c."subjectId" = tah."subjectId"
           AND c."classId" = tah."classId"
        LEFT JOIN public."ClassInfo" ci
            ON ci."id" = tah."classId"
        WHERE (
                u."clientId" = %s
                OR s."clientId" = %s
                OR c."clientId" = %s
              )
          AND u."role"::text ILIKE 'teacher'
          AND (
                %s = ''
                OR s."subject_name" ILIKE %s
              )
          AND (
                %s = 0
                OR tah."classId" = %s
                OR c."classId" = %s
              )
        ORDER BY tah."classId", s."subject_name", teacher_name;
    """

    return run_query(
        query,
        (
            client_id,
            client_id,
            client_id,
            subject_filter,
            f"%{subject_filter}%",
            int(class_id or 0),
            int(class_id or 0),
            int(class_id or 0),
        )
    )
@tool
def analyze_class_performance(client_id: str, class_id: int, term_text: str = ""):
    """Analyze class performance for latest/specific term."""
    marks_response = fetch_marks.invoke({
        "client_id": client_id,
        "class_id": class_id,
        "term_text": term_text,
        "subject_name": "total"
    })

    marks = marks_response.get("marks", [])

    if not marks:
        return {
            "success": False,
            "message": "No marks found",
            "data": marks_response
        }

    total_students = len(marks)
    passed = len([m for m in marks if str(m.get("result_status")).lower() == "passed"])
    failed = len([m for m in marks if str(m.get("result_status")).lower() == "failed"])
    percentages = [float(m.get("percentage") or 0) for m in marks]

    return {
        "success": True,
        "class_id": class_id,
        "term_id": marks_response.get("term_id"),
        "term_name": marks_response.get("term_name"),
        "total_students": total_students,
        "passed": passed,
        "failed": failed,
        "average_percentage": round(sum(percentages) / total_students, 2),
        "top_student": max(marks, key=lambda x: float(x.get("percentage") or 0)),
        "lowest_student": min(marks, key=lambda x: float(x.get("percentage") or 0)),
        "marks": marks
    }
@tool
def fetch_subjects(client_id: str):
    """Backward compatibility wrapper."""
    return fetch_subjects_by_school.invoke({
        "client_id": client_id
    })


@tool
def map_staff_to_subject(client_id: str):
    """Backward compatibility wrapper."""
    return fetch_teacher_subject_class_mapping.invoke({
        "client_id": client_id
    })


@tool
def fetch_all_terms_for_class(class_id: int):
    """Backward compatibility wrapper."""
    query = """
        SELECT
            "id" AS term_id,
            "class_id",
            "term_name",
            "term_short_code",
            "start_date",
            "end_date",
            "session_id",
            "client_id"
        FROM public."ClassSectionTerms"
        WHERE "class_id" = %s
        ORDER BY "start_date", "id";
    """
    return run_query(query, (class_id,))


@tool
def extract_marks_by_subject(term_id: int, subject_name: str = "total"):
    """Backward compatibility wrapper."""
    query = """
        SELECT
            "client_id"
        FROM public."StudentExamResults"
        WHERE "term_id" = %s
        LIMIT 1;
    """
    rows = run_query(query, (term_id,))

    if not rows:
        return []

    client_id = rows[0]["client_id"]

    query = """
        SELECT
            r."id" AS result_id,
            r."student_id",
            CONCAT(u."firstName", ' ', u."lastName") AS student_name,
            r."total_marks",
            r."obtained_marks",
            r."percentage",
            r."result_status",
            r."result_json"
        FROM public."StudentExamResults" r
        JOIN public."UserInfo" u
            ON u."id" = r."student_id"
        WHERE r."client_id" = %s
          AND r."term_id" = %s
          AND u."role"::text ILIKE 'student';
    """

    rows = run_query(query, (client_id, term_id))

    if subject_name.lower() in ["total", "overall", "all"]:
        return rows

    results = []
    for row in rows:
        subjects = (row["result_json"] or {}).get("subjects", {})
        for db_subject, data in subjects.items():
            if db_subject.lower() == subject_name.lower():
                results.append({
                    "student_id": row["student_id"],
                    "student_name": row["student_name"],
                    "subject": db_subject,
                    "obtained": data.get("obtained"),
                    "total": data.get("total"),
                })

    return results