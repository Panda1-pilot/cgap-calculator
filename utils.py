# utils.py

def calculate_gpa(grade_points, credits):
    """
    Calculate GPA for a single semester.
    grade_points: list of GPA points per course
    credits: list of credits per course
    """
    if not grade_points or not credits or len(grade_points) != len(credits):
        return 0
    total_points = sum(g*p for g,p in zip(grade_points, credits))
    total_credits = sum(credits)
    return round(total_points / total_credits, 2) if total_credits else 0

def calculate_cgpa(history):
    """
    Calculate cumulative GPA from history.
    history: list of tuples (semester_gpa, total_credits)
    """
    total_points = sum(gpa*credits for gpa, credits in history)
    total_credits = sum(credits for _, credits in history)
    return round(total_points / total_credits, 2) if total_credits else 0
