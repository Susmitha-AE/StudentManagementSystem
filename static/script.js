
const API_URL = "/api/students";

let editingStudentId = null;

const studentTable = document.getElementById("studentTable");
const studentModal = document.getElementById("studentModal");
const studentForm = document.getElementById("studentForm");
const searchInput = document.getElementById("searchInput");


async function loadStudents(search = "") {
    try {
        const response = await fetch(
            `${API_URL}?search=${encodeURIComponent(search)}`
        );

        if (!response.ok) {
            throw new Error("Unable to load students");
        }

        const students = await response.json();

        displayStudents(students);

        if (!search) {
            updateStatistics(students);
        }

    } catch (error) {
        studentTable.innerHTML = `
            <tr>
                <td colspan="7" class="empty-message">
                    Unable to load student records.
                </td>
            </tr>
        `;
    }
}


function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}


function displayStudents(students) {
    if (students.length === 0) {
        studentTable.innerHTML = `
            <tr>
                <td colspan="7" class="empty-message">
                    No students found.
                </td>
            </tr>
        `;
        return;
    }

    studentTable.innerHTML = students.map(student => `
        <tr>
            <td>${student.id}</td>
            <td class="student-name">${escapeHTML(student.name)}</td>
            <td>${escapeHTML(student.roll_no)}</td>
            <td>${escapeHTML(student.department)}</td>
            <td><span class="year-badge">${student.year} Year</span></td>
            <td>${escapeHTML(student.email)}</td>
            <td>
                <button class="action-btn edit-btn"
                    onclick="editStudent(${student.id})">Edit</button>
                <button class="action-btn delete-btn"
                    onclick="deleteStudent(${student.id})">Delete</button>
            </td>
        </tr>
    `).join("");
}


function updateStatistics(students) {
    document.getElementById("totalStudents").textContent = students.length;

    const departments = new Set(
        students.map(student => student.department.toLowerCase())
    );

    document.getElementById("totalDepartments").textContent =
        departments.size;

    const secondYearCount = students.filter(
        student => student.year === 2
    ).length;

    document.getElementById("secondYear").textContent =
        secondYearCount;
}


function openAddForm() {
    editingStudentId = null;
    studentForm.reset();

    document.getElementById("formTitle").textContent = "Add Student";
    document.getElementById("submitBtn").textContent = "Add Student";
    document.getElementById("roll_no").disabled = false;

    studentModal.style.display = "flex";
}


function closeForm() {
    studentModal.style.display = "none";
    studentForm.reset();
    editingStudentId = null;

    document.getElementById("roll_no").disabled = false;
}


async function editStudent(id) {
    try {
        const response = await fetch(`${API_URL}/${id}`);

        if (!response.ok) {
            throw new Error("Student not found");
        }

        const student = await response.json();

        editingStudentId = id;

        document.getElementById("formTitle").textContent = "Edit Student";
        document.getElementById("submitBtn").textContent = "Save Changes";

        document.getElementById("name").value = student.name;
        document.getElementById("roll_no").value = student.roll_no;
        document.getElementById("roll_no").disabled = true;
        document.getElementById("department").value = student.department;
        document.getElementById("year").value = student.year;
        document.getElementById("email").value = student.email;

        studentModal.style.display = "flex";

    } catch (error) {
        showToast(error.message);
    }
}


studentForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const isEditing = editingStudentId !== null;

    const studentData = {
        name: document.getElementById("name").value.trim(),
        department: document.getElementById("department").value.trim(),
        year: Number(document.getElementById("year").value),
        email: document.getElementById("email").value.trim()
    };

    if (!isEditing) {
        studentData.roll_no = document.getElementById("roll_no").value.trim();
    }

    const url = isEditing
        ? `${API_URL}/${editingStudentId}`
        : API_URL;

    const method = isEditing ? "PUT" : "POST";

    try {
        const response = await fetch(url, {
            method: method,
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(studentData)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message);
        }

        closeForm();
        showToast(result.message);
        await loadStudents(searchInput.value);

    } catch (error) {
        showToast(error.message || "Something went wrong");
    }
});


async function deleteStudent(id) {
    const confirmed = confirm(
        "Are you sure you want to delete this student?"
    );

    if (!confirmed) {
        return;
    }

    try {
        const response = await fetch(`${API_URL}/${id}`, {
            method: "DELETE"
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message);
        }

        showToast(result.message);
        await loadStudents(searchInput.value);

    } catch (error) {
        showToast(error.message);
    }
}


function showToast(message) {
    const toast = document.getElementById("toast");

    toast.textContent = message;
    toast.style.display = "block";

    setTimeout(() => {
        toast.style.display = "none";
    }, 3000);
}


searchInput.addEventListener("input", function() {
    loadStudents(this.value);
});


studentModal.addEventListener("click", function(event) {
    if (event.target === studentModal) {
        closeForm();
    }
});


loadStudents();
