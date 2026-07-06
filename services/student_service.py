import re
import phonenumbers

from psycopg.rows import dict_row

from database import get_database_connection


def normalize_phone_number(phone_number: str) -> str:
    try:
        parsed_phone = phonenumbers.parse(phone_number, "IL")
    except phonenumbers.NumberParseException as error:
        raise ValueError("Invalid phone number format") from error

    national_phone = phonenumbers.format_number(
        parsed_phone,
        phonenumbers.PhoneNumberFormat.NATIONAL,
    )

    return re.sub(r"\D", "", national_phone)

def get_student_by_phone(phone_number: str) -> dict | None:
    normalized_phone = normalize_phone_number(phone_number)

    with get_database_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT
                    student_id,
                    id_number,
                    full_name,
                    phone,
                    email,
                    home_address,
                    enrollment_date,
                    status
                FROM students
                WHERE regexp_replace(phone, '\\D', '', 'g') = %s
                """,
                (normalized_phone,),
            )

            return cursor.fetchone()

def get_student_courses(student_id: int) -> list[dict]:
    with get_database_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT
                    c.course_code,
                    c.course_name,
                    c.is_academic,
                    c.credits,
                    s.display_name AS semester,
                    sc.is_repeated,
                    sc.grade,
                    sc.status
                FROM student_courses sc
                JOIN courses c
                    ON c.course_id = sc.course_id
                JOIN semesters s
                    ON s.semester_id = sc.semester_id
                WHERE sc.student_id = %s
                ORDER BY s.start_date, c.course_code
                """,
                (student_id,),
            )

            return cursor.fetchall()

def get_student_balance(student_id: int):
    with get_database_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT COALESCE(SUM(amount), 0)
                FROM tuition_transactions
                WHERE student_id = %s
                """,
                (student_id,),
            )

            row = cursor.fetchone()

            if row is None:
                raise ValueError("Could not retrieve student balance")

            return row[0]

def get_student_discounts(student_id: int) -> list[dict]:
    with get_database_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT
                    d.discount_name,
                    d.discount_percentage
                FROM student_discounts sd
                JOIN discounts d
                    ON d.discount_id = sd.discount_id
                WHERE sd.student_id = %s
                  AND sd.is_active = TRUE
                ORDER BY d.discount_name
                """,
                (student_id,),
            )

            return cursor.fetchall()

def get_student_data_by_phone(phone_number: str) -> dict | None:
    student = get_student_by_phone(phone_number)

    if student is None:
        return None

    student_id = student["student_id"]

    return {
        "student": student,
        "courses": get_student_courses(student_id),
        "balance": get_student_balance(student_id),
        "discounts": get_student_discounts(student_id),
    }
