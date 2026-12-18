
import argparse
import json
import os
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_NAME = os.path.join(BASE_DIR, "id.json")
ALLOWED_WEB_ORIGINS = {
    "http://localhost:5500",
    "http://127.0.0.1:5500",
}

def default_employees():
    """The 12 employees we start with, used only the first time the program runs."""
    return {
        101: ("Riya Sharma", "HR", "Pune", "2021-03-15"),
        102: ("Amit Verma", "IT", "Mumbai", "2020-07-01"),
        103: ("Neha Gupta", "Finance", "Delhi", "2019-11-20"),
        104: ("Rahul Singh", "IT", "Bengaluru", "2022-01-10"),
        105: ("Priya Nair", "Marketing", "Mumbai", "2021-09-05"),
        106: ("Karan Mehta", "Sales", "Pune", "2018-06-18"),
        107: ("Sneha Kulkarni", "HR", "Pune", "2023-02-27"),
        108: ("Vikram Rao", "Operations", "Hyderabad", "2017-04-12"),
        109: ("Anjali Desai", "IT", "Pune", "2022-08-30"),
        110: ("Mohit Jain", "Finance", "Mumbai", "2020-12-03"),
        111: ("Pooja Iyer", "Marketing", "Chennai", "2023-05-16"),
        112: ("Arjun Reddy", "Sales", "Hyderabad", "2019-01-21"),
    }


def save_data(employees):
    """Write the dictionary into the JSON file."""
    data = {}
    for emp_id in employees:
        data[str(emp_id)] = list(employees[emp_id])
    file = open(FILE_NAME, "w")
    json.dump(data, file, indent=2)
    file.close()


def load_data():
    """Read the JSON file and give back a dictionary of tuples."""
    if not os.path.exists(FILE_NAME):
        employees = default_employees()
        save_data(employees)
        return employees

    try:
        file = open(FILE_NAME, "r")
        data = json.load(file)
        file.close()
    except json.JSONDecodeError:
        print("The data file is damaged. Starting with the default employees.")
        return default_employees()

    employees = {}
    for emp_id in data:
        employees[int(emp_id)] = tuple(data[emp_id])  
    return employees


def ask_number(message):
    """Keep asking until the user types a whole number. Returns None if left blank."""
    while True:
        text = input(message).strip()
        if text == "":
            return None
        if text.isdigit():
            return int(text)
        print("  Please type digits only, for example 115.")


def ask_text(message):
    """Keep asking until the user types something (not empty)."""
    while True:
        text = input(message).strip()
        text = " ".join(text.split())      
        if text != "":
            return text
        print("  This cannot be empty.")


def ask_date(message):
    """Keep asking until the user types a real date in the form YYYY-MM-DD."""
    while True:
        text = input(message).strip()
        try:
            joined = datetime.strptime(text, "%Y-%m-%d")
        except ValueError:
            print("  Please type a real date like 2024-03-15.")
            continue
        if joined > datetime.now():
            print("  The date of joining cannot be in the future.")
        else:
            return text


def same_spelling(value, existing_values):
    """If the user types 'it' and 'IT' already exists, use 'IT'.
    This way one department is not counted as two."""
    for old in existing_values:
        if old.lower() == value.lower():
            return old
    return value


def find_by_id(employees):
    """REQUIREMENT 1: find one employee by ID (one dictionary lookup)."""
    emp_id = ask_number("Enter employee ID: ")
    if emp_id is None:
        print("No ID entered.")
        return
    if emp_id in employees:
        record = employees[emp_id]
        print("\n  ID         :", emp_id)
        print("  Name       :", record[0])
        print("  Department :", record[1])
        print("  City       :", record[2])
        print("  Joined on  :", record[3])
    else:
        print("No employee found with ID", emp_id)


def show_unique(employees):
    """REQUIREMENT 2: show the unique departments and cities using sets."""
    departments = set()
    cities = set()
    for emp_id in employees:
        record = employees[emp_id]
        departments.add(record[1])    
        cities.add(record[2])

    print("\nUnique departments (" + str(len(departments)) + "):")
    print(" ", ", ".join(sorted(departments)))
    print("Unique cities (" + str(len(cities)) + "):")
    print(" ", ", ".join(sorted(cities)))


def show_by_department(employees):
    """REQUIREMENT 3: names grouped by department, in alphabetical order."""
    groups = {}                  
    for emp_id in employees:
        record = employees[emp_id]
        name = record[0]
        department = record[1]
        if department not in groups:
            groups[department] = []  
        groups[department].append(name)

    print()
    for department in sorted(groups):
        names = groups[department]
        names.sort(key=str.lower)  
        print(department + " (" + str(len(names)) + "): " + ", ".join(names))


def show_all(employees):
    """Show every employee in a neat table."""
    if len(employees) == 0:
        print("The directory is empty.")
        return
    print()
    print("ID".ljust(6) + "Name".ljust(20) + "Department".ljust(14) + "City".ljust(12) + "Joined")
    print("-" * 62)
    for emp_id in sorted(employees):
        r = employees[emp_id]
        print(str(emp_id).ljust(6) + r[0].ljust(20) + r[1].ljust(14) + r[2].ljust(12) + r[3])
    print("\nTotal employees:", len(employees))


def search_by_name(employees):
    """Find employees whose name contains the typed text."""
    text = ask_text("Enter part of a name: ").lower()
    found = 0
    for emp_id in sorted(employees):
        if text in employees[emp_id][0].lower():
            print(" ", emp_id, "-", employees[emp_id][0], "|", employees[emp_id][1], "|", employees[emp_id][2])
            found = found + 1
    if found == 0:
        print("No employee has that text in the name.")


def add_employee(employees):
    """Add a new employee and save."""
    emp_id = ask_number("New employee ID: ")
    if emp_id is None or emp_id < 1:
        print("A valid ID (1 or more) is needed.")
        return
    if emp_id in employees:
        print("ID", emp_id, "already exists. IDs must be unique.")
        return

    name = ask_text("Name: ")
    department = same_spelling(ask_text("Department: "), set(r[1] for r in employees.values()))
    city = same_spelling(ask_text("City: "), set(r[2] for r in employees.values()))
    joining = ask_date("Date of joining (YYYY-MM-DD): ")

    employees[emp_id] = (name, department, city, joining)   # a tuple
    save_data(employees)
    print("Employee added and saved.")


def update_employee(employees):
    """Change name, department or city. The date of joining is fixed."""
    emp_id = ask_number("ID of the employee to update: ")
    if emp_id is None or emp_id not in employees:
        print("No employee found with that ID.")
        return

    old = employees[emp_id]
    print("Press Enter to keep the old value.")
    name = input("Name [" + old[0] + "]: ").strip() or old[0]
    department = input("Department [" + old[1] + "]: ").strip() or old[1]
    city = input("City [" + old[2] + "]: ").strip() or old[2]

    department = same_spelling(" ".join(department.split()), set(r[1] for r in employees.values()))
    city = same_spelling(" ".join(city.split()), set(r[2] for r in employees.values()))

    employees[emp_id] = (" ".join(name.split()), department, city, old[3])
    save_data(employees)
    print("Employee updated and saved.")


def delete_employee(employees):
    """Delete an employee after asking for confirmation."""
    emp_id = ask_number("ID of the employee to delete: ")

    if emp_id in employees:
        name = employees[emp_id][0]
        answer = input("Delete " + name + "? (y/n): ")

        if answer.lower() == "y":
            del employees[emp_id]
            save_data(employees)
            print("Employee deleted and saved.")
        else:
            print("Cancelled. Nothing was deleted.")
    else:
        print("No employee found with that ID.")


def show_menu():
    print("\n===== EMPLOYEE DIRECTORY =====")
    print("1. Show all employees")
    print("2. Find employee by ID")
    print("3. Search employee by name")
    print("4. Show unique departments and cities")
    print("5. Show department-wise names (A-Z)")
    print("6. Add employee")
    print("7. Update employee")
    print("8. Delete employee")
    print("0. Exit")


def parse_employee_id(value):
    if isinstance(value, bool):
        raise ValueError("Employee ID must be a positive whole number.")
    if isinstance(value, int):
        emp_id = value
    elif isinstance(value, str) and value.isdigit():
        emp_id = int(value)
    else:
        raise ValueError("Employee ID must be a positive whole number.")
    if emp_id < 1:
        raise ValueError("Employee ID must be a positive whole number.")
    return emp_id


def required_text(value, label):
    if not isinstance(value, str):
        raise ValueError(label + " is required.")
    text = " ".join(value.split())
    if not text:
        raise ValueError(label + " is required.")
    return text


def validate_joining_date(value):
    if not isinstance(value, str):
        raise ValueError("Enter a valid joining date (YYYY-MM-DD).")
    try:
        joined = datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Enter a valid joining date (YYYY-MM-DD).")
    if joined > datetime.now():
        raise ValueError("The date of joining cannot be in the future.")
    return value


class EmployeeRequestHandler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        origin = self.headers.get("Origin")
        if origin in ALLOWED_WEB_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        origin = self.headers.get("Origin")
        if (
            urlsplit(self.path).path != "/api/employees"
            and not urlsplit(self.path).path.startswith("/api/employees/")
        ) or origin not in ALLOWED_WEB_ORIGINS:
            self.send_json(403, {"error": "This web origin is not allowed."})
            return
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", origin)
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "600")
        self.send_header("Vary", "Origin")
        self.end_headers()

    def read_json(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise ValueError("Invalid request body.")
        if length < 1 or length > 65536:
            raise ValueError("Request body must be between 1 and 65536 bytes.")
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ValueError("Request body must contain valid JSON.")

    def send_static_file(self, filename, content_type):
        try:
            with open(os.path.join(BASE_DIR, filename), "rb") as file:
                body = file.read()
        except OSError:
            self.send_json(404, {"error": "Page not found."})
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ("/", "/id.html"):
            self.send_static_file("id.html", "text/html; charset=utf-8")
        elif path == "/id.css":
            self.send_static_file("id.css", "text/css; charset=utf-8")
        elif path == "/id.js":
            self.send_static_file("id.js", "text/javascript; charset=utf-8")
        elif path == "/api/employees":
            employees = load_data()
            self.send_json(200, [
                {
                    "id": emp_id,
                    "name": record[0],
                    "department": record[1],
                    "city": record[2],
                    "joining": record[3],
                }
                for emp_id, record in sorted(employees.items())
            ])
        else:
            self.send_json(404, {"error": "Not found."})

    def do_POST(self):
        if urlsplit(self.path).path != "/api/employees":
            self.send_json(404, {"error": "Not found."})
            return
        try:
            data = self.read_json()
            if not isinstance(data, dict):
                raise ValueError("Request body must be a JSON object.")
            emp_id = parse_employee_id(data.get("id"))
            employees = load_data()
            if emp_id in employees:
                self.send_json(409, {"error": "That employee ID already exists."})
                return
            name = required_text(data.get("name"), "Name")
            department = required_text(data.get("department"), "Department")
            city = required_text(data.get("city"), "City")
            joining = validate_joining_date(data.get("joining"))
            department = same_spelling(
                department, {record[1] for record in employees.values()}
            )
            city = same_spelling(city, {record[2] for record in employees.values()})
            employees[emp_id] = (name, department, city, joining)
            save_data(employees)
            self.send_json(201, {"message": "Employee added."})
        except ValueError as error:
            self.send_json(400, {"error": str(error)})
        except OSError:
            self.send_json(500, {"error": "Could not save employee data."})

    def do_PUT(self):
        parts = urlsplit(self.path).path.rstrip("/").split("/")
        if len(parts) != 4 or parts[:3] != ["", "api", "employees"]:
            self.send_json(404, {"error": "Not found."})
            return
        try:
            emp_id = parse_employee_id(parts[3])
            data = self.read_json()
            if not isinstance(data, dict):
                raise ValueError("Request body must be a JSON object.")
            employees = load_data()
            if emp_id not in employees:
                self.send_json(404, {"error": "Employee not found."})
                return
            old_record = employees[emp_id]
            name = required_text(data.get("name"), "Name")
            department = required_text(data.get("department"), "Department")
            city = required_text(data.get("city"), "City")
            department = same_spelling(
                department, {record[1] for record in employees.values()}
            )
            city = same_spelling(city, {record[2] for record in employees.values()})
            employees[emp_id] = (name, department, city, old_record[3])
            save_data(employees)
            self.send_json(200, {"message": "Employee updated."})
        except ValueError as error:
            self.send_json(400, {"error": str(error)})
        except OSError:
            self.send_json(500, {"error": "Could not save employee data."})

    def do_DELETE(self):
        parts = urlsplit(self.path).path.rstrip("/").split("/")
        if len(parts) != 4 or parts[:3] != ["", "api", "employees"]:
            self.send_json(404, {"error": "Not found."})
            return
        try:
            emp_id = parse_employee_id(parts[3])
        except ValueError as error:
            self.send_json(400, {"error": str(error)})
            return
        employees = load_data()
        if emp_id not in employees:
            self.send_json(404, {"error": "Employee not found."})
            return
        del employees[emp_id]
        try:
            save_data(employees)
        except OSError:
            self.send_json(500, {"error": "Could not save employee data."})
            return
        self.send_json(200, {"message": "Employee deleted."})


def run_web_server(host, port):
    with HTTPServer((host, port), EmployeeRequestHandler) as server:
        address, actual_port = server.server_address[:2]
        print("Employee Directory is running at http://{}:{}".format(address, actual_port))
        print("Press Ctrl+C to stop the server.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nWeb server stopped.")


def main():
    employees = load_data()          
    while True:
        show_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            show_all(employees)
        elif choice == "2":
            find_by_id(employees)
        elif choice == "3":
            search_by_name(employees)
        elif choice == "4":
            show_unique(employees)
        elif choice == "5":
            show_by_department(employees)
        elif choice == "6":
            add_employee(employees)
        elif choice == "7":
            update_employee(employees)
        elif choice == "8":
            delete_employee(employees)
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please type a number from the menu.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Employee Directory")
    parser.add_argument(
        "--web",
        action="store_true",
        help="run the browser-based employee directory",
    )
    parser.add_argument("--host", default="127.0.0.1", help="web server host")
    parser.add_argument("--port", type=int, default=8000, help="web server port")
    args = parser.parse_args()
    if args.web:
        run_web_server(args.host, args.port)
    else:
        main()