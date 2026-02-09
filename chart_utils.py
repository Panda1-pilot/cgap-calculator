# chart_utils.py

import matplotlib.pyplot as plt

def plot_gpa_cgpa(history):
    """
    Plot GPA and CGPA trends across semesters.
    history: list of (gpa, credits)
    """
    gpa_values = [gpa for gpa, _ in history]
    semesters = list(range(1, len(history) + 1))

    # CGPA calculation
    cgpa_values = []
    total_points = 0
    total_credits = 0
    for gpa, cr in history:
        total_points += gpa * cr
        total_credits += cr
        cgpa_values.append(round(total_points / total_credits, 2))

    # Plot
    plt.figure(figsize=(7, 4))
    plt.plot(semesters, gpa_values, marker="o", label="Semester GPA")
    plt.plot(semesters, cgpa_values, marker="s", linestyle="--", label="Cumulative CGPA")
    plt.xlabel("Semester")
    plt.ylabel("GPA / CGPA")
    plt.title("GPA & CGPA Trends")
    plt.legend()
    plt.grid(True)
    return plt
