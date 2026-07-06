def build_student_context(student_data: dict) -> str:
    student = student_data["student"]
    courses = student_data["courses"]
    balance = student_data["balance"]
    discounts = student_data["discounts"]

    course_lines = [
        _format_course(course)
        for course in courses
    ]

    discount_lines = [
        (
            f"- {discount['discount_name']}: "
            f"{discount['discount_percentage']}%"
        )
        for discount in discounts
    ]

    if not discount_lines:
        discount_lines.append("- None")

    return "\n".join(
        [
            "STUDENT RECORD",
            "",
            "PERSONAL DETAILS",
            f"Full name: {student['full_name']}",
            f"ID number: {student['id_number']}",
            f"Phone: {student['phone']}",
            f"Email: {student['email'] or 'Not available'}",
            f"Home address: {student['home_address']}",
            f"Enrollment date: {student['enrollment_date']}",
            f"Student status: {student['status']}",
            "",
            "FINANCIAL INFORMATION",
            f"Current balance: {balance}",
            "",
            "ACTIVE DISCOUNTS",
            *discount_lines,
            "",
            "COURSE ENROLLMENTS",
            *course_lines,
        ]
    )


def _format_course(course: dict) -> str:
    grade = (
        str(course["grade"])
        if course["grade"] is not None
        else "Not available"
    )

    return (
        f"- {course['course_code']} | "
        f"{course['course_name']} | "
        f"Semester: {course['semester']} | "
        f"Status: {course['status']} | "
        f"Credits: {course['credits']} | "
        f"Repeated: {course['is_repeated']} | "
        f"Grade: {grade}"
    )