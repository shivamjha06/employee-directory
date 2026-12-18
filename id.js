const employeeList = document.getElementById("employee-list");
const employeeForm = document.getElementById("employee-form");
const employeeSearch = document.getElementById("employee-search");
const departmentFilter = document.getElementById("department-filter");
const formMessage = document.getElementById("form-message");
const joiningDate = document.getElementById("joining-date");
const API_BASE = window.location.port === "5500" ? "http://127.0.0.1:8000" : "";
let employees = [];

async function request(path, options = {}) {
    let response;
    try {
        response = await fetch(`${API_BASE}${path}`, {
            headers: { "Content-Type": "application/json" },
            ...options,
        });
    } catch (error) {
        throw new Error(
            "Can't connect to the Python server. In the project terminal run " +
            "`python3 id.py --web`, then refresh this page."
        );
    }
    const contentType = response.headers.get("content-type") || "";
    if (!contentType.includes("application/json")) {
        throw new Error(
            "The Python API was not reached. Start it with `python3 id.py --web` " +
            "and open http://127.0.0.1:8000 (not the Live Server URL)."
        );
    }
    const result = await response.json();
    if (!response.ok) {
        throw new Error(result.error || "The request could not be completed.");
    }
    return result;
}

function showMessage(message, isError = false) {
    formMessage.textContent = message;
    formMessage.className = isError ? "message error" : "message";
    formMessage.hidden = !message;
}

function addCell(row, value) {
    const cell = document.createElement("td");
    cell.textContent = value;
    row.appendChild(cell);
    return cell;
}

function renderEmployees() {
    const search = employeeSearch.value.trim().toLowerCase();
    const department = departmentFilter.value;
    const departments = [...new Set(employees.map((employee) => employee.department))]
        .sort((left, right) => left.localeCompare(right));
    const selectedDepartment = departmentFilter.value;

    departmentFilter.replaceChildren(new Option("All Departments", ""));
    departments.forEach((value) => departmentFilter.add(new Option(value, value)));
    departmentFilter.value = departments.includes(selectedDepartment) ? selectedDepartment : "";

    document.getElementById("total-employees").textContent = employees.length;
    document.getElementById("total-departments").textContent = departments.length;
    document.getElementById("total-cities").textContent =
        new Set(employees.map((employee) => employee.city)).size;
    document.getElementById("department-summary").textContent =
        departments.length ? departments.join(" · ") : "No departments yet.";

    const visibleEmployees = employees.filter((employee) =>
        employee.name.toLowerCase().includes(search)
        && (!department || employee.department === department)
    );
    employeeList.replaceChildren();

    if (!visibleEmployees.length) {
        const row = document.createElement("tr");
        const cell = addCell(row, "No employees match your search.");
        cell.colSpan = 6;
        cell.className = "empty-state";
        employeeList.appendChild(row);
        return;
    }

    visibleEmployees.forEach((employee) => {
        const row = document.createElement("tr");
        addCell(row, employee.id);
        addCell(row, employee.name);

        const departmentCell = document.createElement("td");
        const badge = document.createElement("span");
        badge.className = "badge";
        badge.textContent = employee.department;
        departmentCell.appendChild(badge);
        row.appendChild(departmentCell);

        addCell(row, employee.city);
        addCell(row, employee.joining);

        const actions = document.createElement("td");
        const editButton = document.createElement("button");
        editButton.type = "button";
        editButton.className = "button secondary";
        editButton.dataset.action = "edit";
        editButton.dataset.id = employee.id;
        editButton.textContent = "Edit";

        const deleteButton = document.createElement("button");
        deleteButton.type = "button";
        deleteButton.className = "button danger";
        deleteButton.dataset.action = "delete";
        deleteButton.dataset.id = employee.id;
        deleteButton.textContent = "Delete";

        actions.append(editButton, deleteButton);
        row.appendChild(actions);
        employeeList.appendChild(row);
    });
}

async function loadEmployees() {
    try {
        employees = await request("/api/employees");
        renderEmployees();
    } catch (error) {
        showMessage(error.message, true);
    }
}

function resetFormMode() {
    document.getElementById("original-id").value = "";
    document.getElementById("form-title").textContent = "Add New Employee";
    document.getElementById("employee-id").disabled = false;
    joiningDate.disabled = false;
}

employeeForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const originalId = document.getElementById("original-id").value;
    const payload = {
        name: document.getElementById("employee-name").value,
        department: document.getElementById("department").value,
        city: document.getElementById("city").value,
    };

    try {
        if (originalId) {
            await request(`/api/employees/${originalId}`, {
                method: "PUT",
                body: JSON.stringify(payload),
            });
        } else {
            payload.id = Number(document.getElementById("employee-id").value);
            payload.joining = joiningDate.value;
            await request("/api/employees", {
                method: "POST",
                body: JSON.stringify(payload),
            });
        }
        employeeForm.reset();
        resetFormMode();
        showMessage(originalId ? "Employee updated." : "Employee added.");
        await loadEmployees();
    } catch (error) {
        showMessage(error.message, true);
    }
});

employeeForm.addEventListener("reset", () => {
    window.setTimeout(resetFormMode, 0);
});

employeeList.addEventListener("click", async (event) => {
    const button = event.target.closest("button[data-action]");
    if (!button) {
        return;
    }

    const employee = employees.find((item) => item.id === Number(button.dataset.id));
    if (!employee) {
        return;
    }

    if (button.dataset.action === "edit") {
        document.getElementById("original-id").value = employee.id;
        document.getElementById("form-title").textContent = `Edit Employee ${employee.id}`;
        document.getElementById("employee-id").value = employee.id;
        document.getElementById("employee-id").disabled = true;
        document.getElementById("employee-name").value = employee.name;
        document.getElementById("department").value = employee.department;
        document.getElementById("city").value = employee.city;
        joiningDate.value = employee.joining;
        joiningDate.disabled = true;
        showMessage("Joining date cannot be changed.");
        document.getElementById("add-employee").scrollIntoView({ behavior: "smooth" });
        return;
    }

    if (button.dataset.action === "delete"
        && window.confirm(`Delete ${employee.name}?`)) {
        try {
            await request(`/api/employees/${employee.id}`, { method: "DELETE" });
            showMessage("Employee deleted.");
            await loadEmployees();
        } catch (error) {
            showMessage(error.message, true);
        }
    }
});

employeeSearch.addEventListener("input", renderEmployees);
departmentFilter.addEventListener("change", renderEmployees);
loadEmployees();
