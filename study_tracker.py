import os
import csv
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

CSV_FILE = "study_log.csv"
FIELDNAMES = ["day", "subject", "minutes"]
DAY_NAMES = {
    1: "Monday",
    2: "Tuesday",
    3: "Wednesday",
    4: "Thursday",
    5: "Friday",
    6: "Saturday",
    7: "Sunday",
}


class StudySession:
    """Represents a single study session record."""

    def __init__(self, day: int, subject: str, minutes: int):
        if not isinstance(day, int) or day < 1 or day > 7:
            raise ValueError("Day must be an integer between 1 (Monday) and 7 (Sunday).")
        cleaned_subject = subject.strip()
        if not cleaned_subject:
            raise ValueError("Subject cannot be empty.")
        if not isinstance(minutes, int) or minutes <= 0:
            raise ValueError("Minutes studied must be a positive whole number.")

        self.day = day
        self.subject = cleaned_subject
        self.minutes = minutes

    def to_dict(self) -> dict:
        return {
            "day": self.day,
            "subject": self.subject,
            "minutes": self.minutes,
        }

    def __str__(self) -> str:
        day_label = DAY_NAMES.get(self.day, f"Day {self.day}")
        return f"Day {self.day} ({day_label}) | {self.subject:<12} | {self.minutes} mins"


def ensure_csv_exists(filepath: str = CSV_FILE) -> None:
    """Creates the CSV file with headers if it does not already exist."""
    if not os.path.exists(filepath):
        with open(filepath, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()


def load_dataframe(filepath: str = CSV_FILE) -> pd.DataFrame:
    """Loads the study log CSV into a validated Pandas DataFrame."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Data file '{filepath}' was not found.")

    df = pd.read_csv(filepath)
    if df.empty:
        raise ValueError(f"'{filepath}' has no recorded study sessions.")

    for col in FIELDNAMES:
        if col not in df.columns:
            raise ValueError(f"Missing required column '{col}' in '{filepath}'.")

    df["day"] = pd.to_numeric(df["day"], errors="raise").astype(int)
    df["subject"] = df["subject"].astype(str).str.strip()
    df["minutes"] = pd.to_numeric(df["minutes"], errors="raise").astype(int)

    if (df["day"] < 1).any() or (df["day"] > 7).any():
        raise ValueError("Found day values outside the valid range 1–7.")
    if (df["minutes"] <= 0).any():
        raise ValueError("Found non-positive minute values in CSV.")

    return df


def add_session(filepath: str = CSV_FILE) -> None:
    """Prompts the user for session details, validates input, and appends to CSV."""
    print("\n--- Add a Study Session ---")
    try:
        day_input = input("Enter day (1=Mon ... 7=Sun): ").strip()
        day = int(day_input)

        subject = input("Enter subject: ").strip()

        minutes_input = input("Enter minutes studied (positive whole number): ").strip()
        minutes = int(minutes_input)

        session = StudySession(day=day, subject=subject, minutes=minutes)
        ensure_csv_exists(filepath)

        with open(filepath, mode="a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writerow(session.to_dict())

        print(f"Saved: {session}")
    except ValueError as exc:
        print(f"Invalid input: {exc}")
    except OSError as exc:
        print(f"File error while saving session: {exc}")


def view_saved_sessions(filepath: str = CSV_FILE) -> None:
    """Displays all saved sessions from the CSV file."""
    print("\n--- Saved Study Sessions ---")
    try:
        df = load_dataframe(filepath)
        for idx, row in df.iterrows():
            session = StudySession(
                day=int(row["day"]),
                subject=str(row["subject"]),
                minutes=int(row["minutes"]),
            )
            print(f"{idx + 1:>2}. {session}")
    except (FileNotFoundError, ValueError) as exc:
        print(f"Could not display sessions: {exc}")


def show_summary(filepath: str = CSV_FILE) -> None:
    """Calculates NumPy statistics and Pandas grouped summaries."""
    print("\n--- Weekly Study Time Summary ---")
    try:
        df = load_dataframe(filepath)

        # NumPy statistics on minutes column
        minutes_arr: np.ndarray = df["minutes"].to_numpy(dtype=np.float64)
        total_minutes = float(np.sum(minutes_arr))
        avg_minutes = float(np.mean(minutes_arr))
        longest_session = float(np.max(minutes_arr))

        print("\n[NumPy Session Statistics]")
        print(f"Total Study Time     : {total_minutes:.0f} minutes")
        print(f"Average per Session  : {avg_minutes:.2f} minutes")
        print(f"Longest Study Session: {longest_session:.0f} minutes")

        # Pandas grouping by subject
        by_subject = (
            df.groupby("subject", as_index=True)["minutes"]
            .sum()
            .sort_values(ascending=False)
        )
        print("\n[Pandas Total Minutes by Subject]")
        for subj, mins in by_subject.items():
            print(f"  {subj:<14}: {mins} mins")

        # Pandas grouping by day in day order
        by_day = (
            df.groupby("day", as_index=True)["minutes"]
            .sum()
            .sort_index(ascending=True)
        )
        print("\n[Pandas Total Minutes by Day]")
        for day_num, mins in by_day.items():
            label = DAY_NAMES.get(int(day_num), f"Day {day_num}")
            print(f"  Day {day_num} ({label:<9}): {mins} mins")

    except (FileNotFoundError, ValueError) as exc:
        print(f"Unable to generate summary: {exc}")


def display_charts(filepath: str = CSV_FILE) -> None:
    """Generates bar chart by subject and line chart by recorded day in day order."""
    print("\n--- Generating Study Charts ---")
    try:
        df = load_dataframe(filepath)

        subject_totals = (
            df.groupby("subject", as_index=True)["minutes"]
            .sum()
            .sort_values(ascending=False)
        )
        day_totals = (
            df.groupby("day", as_index=True)["minutes"]
            .sum()
            .sort_index(ascending=True)
        )

        # 1. Bar chart: Total minutes by subject
        plt.figure(figsize=(8, 5))
        plt.bar(subject_totals.index, subject_totals.values, color="#4C72B0")
        plt.title("Total Study Minutes by Subject")
        plt.xlabel("Subject")
        plt.ylabel("Total Minutes Studied")
        plt.tight_layout()
        subject_chart_path = "minutes_by_subject.png"
        plt.savefig(subject_chart_path, dpi=150)
        plt.show()
        plt.close()

        # 2. Line chart: Total minutes by recorded day in day order
        day_labels = [
            f"{d} ({DAY_NAMES.get(int(d), '')[:3]})" for d in day_totals.index
        ]
        plt.figure(figsize=(8, 5))
        plt.plot(
            day_totals.index,
            day_totals.values,
            marker="o",
            linestyle="-",
            color="#2E8B57",
        )
        plt.title("Total Study Minutes by Recorded Day")
        plt.xlabel("Day of Week (1 = Monday)")
        plt.ylabel("Total Minutes Studied")
        plt.xticks(ticks=day_totals.index, labels=day_labels)
        plt.grid(True, linestyle="--", alpha=0.4)
        plt.tight_layout()
        day_chart_path = "minutes_by_day.png"
        plt.savefig(day_chart_path, dpi=150)
        plt.show()
        plt.close()

        print(f"Charts saved as '{subject_chart_path}' and '{day_chart_path}'.")

    except (FileNotFoundError, ValueError) as exc:
        print(f"Unable to display charts: {exc}")


def print_menu() -> None:
    print("\n======================================")
    print("       WEEKLY STUDY TIME TRACKER      ")
    print("======================================")
    print("1. Add a session")
    print("2. View saved sessions")
    print("3. Show a summary")
    print("4. Display charts")
    print("5. Exit")
    print("======================================")


def main() -> None:
    ensure_csv_exists(CSV_FILE)
    while True:
        print_menu()
        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            add_session(CSV_FILE)
        elif choice == "2":
            view_saved_sessions(CSV_FILE)
        elif choice == "3":
            show_summary(CSV_FILE)
        elif choice == "4":
            display_charts(CSV_FILE)
        elif choice == "5":
            print("Exiting Weekly Study Time Tracker. Keep up the great work!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
