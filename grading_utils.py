# grading_utils.py

def convert_marks_to_grade(marks):
    """
    Convert percentage marks to letter grade and GPA.
    """
    if marks >= 93:
        return "A", 4.0
    elif marks >= 89:
        return "A-", 3.7
    elif marks >= 86:
        return "B+", 3.3
    elif marks >= 82:
        return "B", 3.0
    elif marks >= 79:
        return "B-", 2.7
    elif marks >= 75:
        return "C+", 2.3
    elif marks >= 72:
        return "C", 2.0
    elif marks >= 69:
        return "C-", 1.7
    elif marks >= 65:
        return "D+", 1.3
    elif marks >= 60:
        return "D", 1.0
    else:
        return "F", 0.0
