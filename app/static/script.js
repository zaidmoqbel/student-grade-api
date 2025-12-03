let token = null;
let selectedCourseId = null;
let selectedCourseName = null;

const API_BASE = ""; // same origin (http://127.0.0.1:8000)

// ---------- Helpers ----------

function authHeaders(isJson = true) {
  const headers = {};
  if (isJson) headers["Content-Type"] = "application/json";
  if (token) headers["Authorization"] = "Bearer " + token;
  return headers;
}

function setLoginMessage(msg) {
  document.getElementById("login-message").innerText = msg;
}

// ---------- AUTH ----------

async function register() {
  const username = document.getElementById("login-username").value;
  const password = document.getElementById("login-password").value;

  if (!username || !password) {
    setLoginMessage("Please fill username and password.");
    return;
  }

  const url = API_BASE + `/auth/register?username=${encodeURIComponent(username)}&password=${encodeURIComponent(password)}`;

  try {
    const res = await fetch(url, { method: "POST" });
    const data = await res.json().catch(() => ({}));

    if (!res.ok) {
      setLoginMessage("Register failed: " + (data.detail || res.statusText));
      return;
    }

    setLoginMessage("Registered: " + (data.message || "OK"));
  } catch (err) {
    console.error(err);
    setLoginMessage("Error registering.");
  }
}

async function login() {
  const username = document.getElementById("login-username").value;
  const password = document.getElementById("login-password").value;

  if (!username || !password) {
    setLoginMessage("Please fill username and password.");
    return;
  }

  const formData = new URLSearchParams();
  formData.append("username", username);
  formData.append("password", password);

  try {
    const res = await fetch(API_BASE + "/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: formData
    });

    const data = await res.json().catch(() => ({}));

    if (!res.ok) {
      setLoginMessage("Login failed: " + (data.detail || res.statusText));
      return;
    }

    token = data.access_token;
    setLoginMessage("Login successful.");

    document.getElementById("login-section").style.display = "none";
    document.getElementById("app-section").style.display = "block";

    // initial load
    loadCourses();
    loadOverallGpa();
  } catch (err) {
    console.error(err);
    setLoginMessage("Error logging in.");
  }
}

// ---------- COURSES ----------

async function loadCourses() {
  try {
    const res = await fetch(API_BASE + "/courses", {
      headers: authHeaders(false)
    });
    if (!res.ok) {
      console.error("Failed to load courses");
      return;
    }
    const courses = await res.json();

    const tbody = document.getElementById("courses-table-body");
    tbody.innerHTML = "";

    courses.forEach((course) => {
      const tr = document.createElement("tr");

      const tdId = document.createElement("td");
      tdId.textContent = course.id;
      tr.appendChild(tdId);

      const tdName = document.createElement("td");
      tdName.textContent = course.name;
      tr.appendChild(tdName);

      const tdActions = document.createElement("td");

      const btnSelect = document.createElement("button");
      btnSelect.textContent = "View Grades";
      btnSelect.onclick = () => {
        selectedCourseId = course.id;
        selectedCourseName = course.name;
        document.getElementById("selected-course-name").innerText = course.name;
        loadGrades(course.id);
      };
      tdActions.appendChild(btnSelect);

      const btnDelete = document.createElement("button");
      btnDelete.textContent = "Delete";
      btnDelete.style.marginLeft = "8px";
      btnDelete.onclick = () => deleteCourse(course.id);
      tdActions.appendChild(btnDelete);

      tr.appendChild(tdActions);
      tbody.appendChild(tr);
    });
  } catch (err) {
    console.error(err);
  }
}

async function createCourse() {
  const name = document.getElementById("new-course-name").value;
  if (!name) {
    alert("Please enter a course name");
    return;
  }

  try {
    const res = await fetch(API_BASE + "/courses", {
      method: "POST",
      headers: authHeaders(true),
      body: JSON.stringify({ name })
    });
    const data = await res.json().catch(() => ({}));

    if (!res.ok) {
      alert("Failed to create course: " + (data.detail || res.statusText));
      return;
    }

    document.getElementById("new-course-name").value = "";
    await loadCourses();
    await loadOverallGpa();
  } catch (err) {
    console.error(err);
  }
}

async function deleteCourse(courseId) {
  if (!confirm("Delete this course?")) return;

  try {
    const res = await fetch(API_BASE + `/courses/${courseId}`, {
      method: "DELETE",
      headers: authHeaders(false)
    });
    const data = await res.json().catch(() => ({}));

    if (!res.ok) {
      alert("Failed to delete course: " + (data.detail || res.statusText));
      return;
    }

    if (selectedCourseId === courseId) {
      selectedCourseId = null;
      selectedCourseName = null;
      document.getElementById("selected-course-name").innerText = "None";
      document.getElementById("grades-table-body").innerHTML = "";
    }

    await loadCourses();
    await loadOverallGpa();
  } catch (err) {
    console.error(err);
  }
}

// ---------- GRADES ----------

async function loadGrades(courseId) {
  try {
    const res = await fetch(API_BASE + `/courses/${courseId}/grades`, {
      headers: authHeaders(false)
    });
    if (!res.ok) {
      console.error("Failed to load grades");
      return;
    }

    const grades = await res.json();
    const tbody = document.getElementById("grades-table-body");
    tbody.innerHTML = "";

    grades.forEach((g) => {
      const tr = document.createElement("tr");

      const tdId = document.createElement("td");
      tdId.textContent = g.id;
      tr.appendChild(tdId);

      const tdType = document.createElement("td");
      tdType.textContent = g.grade_type;
      tr.appendChild(tdType);

      const tdPerc = document.createElement("td");
      tdPerc.textContent = g.percentage;
      tr.appendChild(tdPerc);

      const tdValue = document.createElement("td");
      tdValue.textContent = g.value;
      tr.appendChild(tdValue);

      const tdUpdate = document.createElement("td");
      const inputVal = document.createElement("input");
      inputVal.type = "number";
      inputVal.style.width = "80px";
      inputVal.value = g.value;
      tdUpdate.appendChild(inputVal);

      const btnUpdate = document.createElement("button");
      btnUpdate.textContent = "Save";
      btnUpdate.onclick = () => {
        const newVal = parseFloat(inputVal.value);
        if (Number.isNaN(newVal)) {
          alert("Enter a numeric value");
          return;
        }
        updateGrade(g.id, g.grade_type, g.percentage, newVal);
      };
      tdUpdate.appendChild(btnUpdate);
      tr.appendChild(tdUpdate);

      const tdDelete = document.createElement("td");
      const btnDelete = document.createElement("button");
      btnDelete.textContent = "Delete";
      btnDelete.onclick = () => deleteGrade(g.id);
      tdDelete.appendChild(btnDelete);
      tr.appendChild(tdDelete);

      tbody.appendChild(tr);
    });
  } catch (err) {
    console.error(err);
  }
}

async function addGrade() {
  if (!selectedCourseId) {
    alert("Select a course first.");
    return;
  }
  const type = document.getElementById("grade-type").value;
  const perc = parseInt(document.getElementById("grade-percentage").value, 10);
  const val = parseFloat(document.getElementById("grade-value").value);

  if (!type || Number.isNaN(perc) || Number.isNaN(val)) {
    alert("Fill type, percentage, and value.");
    return;
  }

  try {
    const res = await fetch(API_BASE + `/courses/${selectedCourseId}/grades`, {
      method: "POST",
      headers: authHeaders(true),
      body: JSON.stringify({
        grade_type: type,
        percentage: perc,
        value: val
      })
    });
    const data = await res.json().catch(() => ({}));

    if (!res.ok) {
      alert("Failed to add grade: " + (data.detail || res.statusText));
      return;
    }

    document.getElementById("grade-type").value = "";
    document.getElementById("grade-percentage").value = "";
    document.getElementById("grade-value").value = "";

    await loadGrades(selectedCourseId);
    await loadOverallGpa();
  } catch (err) {
    console.error(err);
  }
}

async function updateGrade(gradeId, gradeType, percentage, value) {
  try {
    const res = await fetch(API_BASE + `/grades/${gradeId}`, {
      method: "PUT",
      headers: authHeaders(true),
      body: JSON.stringify({
        grade_type: gradeType,
        percentage: percentage,
        value: value
      })
    });
    const data = await res.json().catch(() => ({}));

    if (!res.ok) {
      alert("Failed to update grade: " + (data.detail || res.statusText));
      return;
    }

    await loadGrades(selectedCourseId);
    await loadOverallGpa();
  } catch (err) {
    console.error(err);
  }
}

async function deleteGrade(gradeId) {
  if (!confirm("Delete this grade?")) return;

  try {
    const res = await fetch(API_BASE + `/grades/${gradeId}`, {
      method: "DELETE",
      headers: authHeaders(false)
    });
    const data = await res.json().catch(() => ({}));

    if (!res.ok) {
      alert("Failed to delete grade: " + (data.detail || res.statusText));
      return;
    }

    await loadGrades(selectedCourseId);
    await loadOverallGpa();
  } catch (err) {
    console.error(err);
  }
}

// ---------- OVERALL GPA ----------

async function loadOverallGpa() {
  try {
    const res = await fetch(API_BASE + "/summary/gpa", {
      headers: authHeaders(false)
    });
    if (!res.ok) {
      console.error("Failed to load GPA");
      return;
    }
    const data = await res.json();
    const container = document.getElementById("overall-gpa");

    container.innerHTML = "";
    const overall = data.overall_gpa;
    const courses = Array.isArray(data.courses) ? data.courses : [];

    let html = "";

    html += `<p><strong>Overall GPA:</strong> ${overall ?? "N/A"}</p>`;

    if (courses.length > 0) {
      html += `
        <table>
          <thead>
            <tr>
              <th>Course ID</th>
              <th>Course Name</th>
              <th>Course GPA</th>
            </tr>
          </thead>
          <tbody>
      `;

      courses.forEach((c) => {
        html += `
          <tr>
            <td>${c.course_id}</td>
            <td>${c.course_name}</td>
            <td>${c.gpa}</td>
          </tr>
        `;
      });

      html += `
          </tbody>
        </table>
      `;
    } else {
      html += `<p class="small">No courses found yet. Add some courses and grades to see GPA.</p>`;
    }

    container.innerHTML = html;
  } catch (err) {
    console.error(err);
  }
}
