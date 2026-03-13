
Student Information System (SIS)
A modern, standalone desktop application designed to manage student records, track academic events, and visualize enrollment statistics. Built entirely in Python, this system features a highly polished dark-mode graphical interface, secure authentication, a safe-delete archiving system, and a local SQLite database.

Features
Interactive Dashboard & Live Clock: View real-time enrollment statistics visualized with Matplotlib (Bar, Pie, and Donut charts), alongside a live digital clock and quick-stat cards.

Student Management: Create, read, and update student profiles. Includes instant search filtering, input validation, and CSV export capabilities.

Safe-Delete Archive System: Protects against accidental data loss. Instead of immediate deletion, students are moved to an "Archive" with an optional reason (e.g., Graduated, LOA). Administrators can restore these records or permanently delete them from a dedicated panel.

Academic Calendar: Schedule and track university events, exams, and administrative deadlines using an interactive visual calendar grid.
Secure Authentication: Account passwords are securely hashed using bcrypt.

Refined Custom UI/UX: A sleek, dark-themed interface built with PyQt6. Features smooth property animations, clean semantic gradients, borderless custom modal dialogs, and a polished visual hierarchy free of graphical artifacts.

Prerequisites
Ensure you have Python 3.8 or newer installed on your machine. You will need to install the required third-party libraries:

pip install PyQt6 matplotlib bcrypt
or
pip install -r requirements.txt

Installation & Setup
Clone or Download the Repository:
Download the project files to your local machine.

Add the Logo:
Ensure there is a file named Logo.png in the same directory as the main script for the application branding to load correctly.

Run the Application:
Execute the main Python script from your terminal or command prompt:
python main.py
(Note: Replace main.py with the actual name of your script).

Default Credentials
On the first launch, the system will automatically generate a local sis.db database file and populate it with default accounts, sample student data, and upcoming calendar events.

You can log in using the following credentials:

Administrator
Username: admin
Password: admin123

Registrar Staff
Username: registrar
Password: reg2024

Language: Python
GUI Framework: PyQt6
Database: SQLite3 (Local file-based)
Data Visualization: Matplotlib (via FigureCanvasQTAgg)
Security: bcrypt
Authors
Vincent Baculo
Reyniel Calape