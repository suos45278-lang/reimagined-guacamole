SQL Injection Simulator

A lightweight Python-based SQL Injection simulator for educational purposes.

SQL Injection Simulator is a local web application designed to help users understand how SQL Injection works through practical exercises.

The application provides two different login environments: a deliberately vulnerable mode and a secure mode using parameterized SQL queries. Users can experiment with SQL injection payloads, observe query behavior, and understand how insecure database queries can be exploited and prevented.

The application runs directly on your own device using Python. No external server or database installation is required.

---

Features

- Vulnerable Mode: Demonstrates SQL queries vulnerable to SQL Injection.
- Secure Mode: Uses parameterized SQL queries to prevent SQL injection.
- Database Viewer: Displays sample accounts and user roles.
- Welcome Page: Displays account information after successful login.
- Local Web Interface: Access the simulator through your browser.
- Cross-platform Support: Compatible with Android, Windows, and Linux.
- Standalone Application: Runs independently using a single Python file.

Default Accounts

The following accounts are included in the simulator.

Username| Password| Role
"alice"| "alice123"| User
"bob"| "bob123"| User
"admin"| "admin123"| Administrator
"guest"| "guest123"| Guest
"root"| "root123"| Root
"developer"| "dev123"| Developer

Note: These are demonstration accounts stored in a temporary SQLite database. They are not real operating system accounts.

---

Installation and Usage

Android - Termux

Step 1. Install Python

pkg update && pkg upgrade -y
pkg install python -y

Step 2. Download "app.py"

Download the source file from this repository and save it to your Downloads folder.

Step 3. Navigate to the file

termux-setup-storage
cd ~/storage/downloads

Step 4. Run the application

python app.py

Step 5. Open the simulator

Open your Android browser and visit:

http://127.0.0.1:8080

Windows

Step 1. Install Python 3

Download Python from:

https://www.python.org/downloads/

Step 2. Open CMD or PowerShell

Navigate to the directory containing "app.py".

Step 3. Run the application

python app.py

Step 4. Open your browser

http://127.0.0.1:8080

Linux

Step 1. Install Python 3

For Debian or Ubuntu:

sudo apt update
sudo apt install python3 -y

Step 2. Navigate to the application directory

cd /path/to/app

Step 3. Start the simulator

python3 app.py

Step 4. Open your browser

http://127.0.0.1:8080

---

Practice Guide

1. Start the application using Python.
2. Open the Vulnerable page.
3. Enter a sample username and password or experiment with SQL injection payloads.
4. Observe the authentication result.
5. Open the Secure page.
6. Repeat the same experiment.
7. Compare the results between the two modes.
8. Open the Database page to inspect the sample accounts.

The purpose is to understand how SQL injection changes query behavior and why parameterized queries are important.

Learning Objectives

This project introduces users to:

- SQL query structures and syntax.
- SQL Injection fundamentals.
- Unsafe SQL string concatenation.
- Authentication weaknesses caused by insecure queries.
- Parameterized SQL queries.
- Basic Python web server development.
- SQLite database operations.
- Secure coding principles.

---

Technical Information

Component| Technology
Programming Language| Python 3
Database| SQLite
Web Server| Python HTTP Server
Interface| HTML / CSS
Main File| "app.py"
Default Address| "127.0.0.1:8080"
External Dependencies| None

Important Security Notice

This application intentionally contains a vulnerable SQL query for educational demonstration.

The vulnerable functionality is intended to be used exclusively within the local simulator.

- Do not expose the vulnerable application to the public Internet.
- Do not use the simulator to attack websites or systems belonging to others.
- Do not attempt unauthorized access to third-party systems.
- Only test systems that you own or have explicit permission to assess.
- Keep the application bound to "127.0.0.1".

---

Disclaimer and Limitation of Liability

Please read this section carefully before using the software.

SQL Injection Simulator is provided strictly for educational, research, and cybersecurity learning purposes.

By downloading, installing, copying, modifying, or using this software, you acknowledge and agree to the following terms:

1. Personal Responsibility: You are solely responsible for your actions and the manner in which you use this software.

2. No Responsibility for Misuse: The developer and contributors are not responsible for unauthorized activities, misuse, or improper application of this software by users.

3. No Liability for Damages: To the maximum extent permitted by applicable law, the developer and contributors shall not be liable for any direct or indirect damages, financial losses, data loss, system failures, security incidents, or other consequences resulting from the use or inability to use this software.

4. Legal Compliance: Users are responsible for complying with all applicable laws and regulations in their jurisdiction.

5. Authorized Testing Only: Users must only perform security testing on systems and applications they own or have explicit authorization to test.

6. No Warranty: This software is provided "AS IS" and "AS AVAILABLE", without warranties or guarantees of any kind, express or implied.

7. No Professional Security Guarantee: The developer does not guarantee that this software is suitable for production environments, professional security assessments, or any specific purpose.

8. Independent Use: Users who download and execute the source code on their own devices do so independently and at their own risk.

To the fullest extent permitted by applicable law, the developer and contributors disclaim liability for claims, losses, or damages arising from the use, modification, distribution, or misuse of this software.

USE AT YOUR OWN RISK.

Nothing in this disclaimer is intended to exclude or limit liability where such exclusion or limitation is prohibited by applicable law.

---

License

Specify a license before redistributing or modifying this project.

Unless a license is explicitly provided, no additional permissions are granted beyond those required by applicable law.

Project Information

- Project Name: SQL Injection Simulator
- Main File: "app.py"
- Language: Python
- Database: SQLite
- Supported Platforms: Android (Termux), Windows, Linux
- Category: Cybersecurity Education
- Purpose: SQL Injection Simulation and Secure Coding Education

---

Understand SQL Injection. Experiment in a controlled environment. Learn to write secure code.
