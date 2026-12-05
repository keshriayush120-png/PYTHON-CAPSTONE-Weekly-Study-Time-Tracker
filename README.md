# Weekly Study Time Tracker

A menu-driven Python application that helps students log weekly study sessions, inspect saved records, compute summary statistics with NumPy and Pandas, and visualize study patterns with Matplotlib.

## Project Structure & Design Plan

- **`day` (int, `1`–`7`)**: Represents the day of the week (`1` = Monday through `7` = Sunday).
- **`subject` (str)**: Non-empty name of the subject studied (e.g., `Python`, `Math`).
- **`minutes` (int)**: Positive whole number representing study duration in minutes.
- **`StudySession` class**: Encapsulates a single study record with constructor validation (`__init__`) and formatting helpers.
- **Menu loop (`main`)**: Uses a `while` loop, conditional branching, and modular functions for adding sessions, viewing saved records, showing summary statistics, rendering charts, and exiting.

## Setup and Run Instructions

1. **Ensure Python 3.9+** is installed.
2. **Install required packages**:
   ```bash
   pip install numpy pandas matplotlib
