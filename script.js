// ================= USER SIGNUP =================

function signup() {

    let name =
    document.getElementById("name").value;

    let email =
    document.getElementById("email").value;

    let password =
    document.getElementById("password").value;

    if(name === "" || email === "" || password === "") {

        alert("Please fill all fields");
        return;
    }

    let users =
    JSON.parse(localStorage.getItem("users"))
    || [];

    let existingUser =
    users.find(user => user.email === email);

    if(existingUser) {

        alert("User already exists");
        return;
    }

    let userId =
    "USER" + Math.floor(Math.random() * 100000);

    let user = {

        id: userId,

        name: name,

        email: email,

        password: password
    };

    users.push(user);

    localStorage.setItem(
        "users",
        JSON.stringify(users)
    );

    alert("Signup Successful");

    window.location.href =
    "login.html";
}



// ================= USER LOGIN =================

function login() {

    let email =
    document.getElementById("loginEmail").value;

    let password =
    document.getElementById("loginPassword").value;

    let users =
    JSON.parse(localStorage.getItem("users"))
    || [];

    let user =
    users.find(
        u => u.email === email &&
        u.password === password
    );

    if(!user) {

        alert("Invalid Credentials");
        return;
    }

    localStorage.setItem(
        "currentUser",
        JSON.stringify(user)
    );

    alert("Login Successful");

    window.location.href =
    "dashboard.html";
}



// ================= ADMIN SIGNUP =================

function adminSignup() {

    let name =
    document.getElementById("adminName").value;

    let email =
    document.getElementById("adminEmail").value;

    let password =
    document.getElementById("adminPassword").value;

    if(name === "" || email === "" || password === "") {

        alert("Please fill all fields");
        return;
    }

    let admins =
    JSON.parse(localStorage.getItem("admins"))
    || [];

    let existingAdmin =
    admins.find(admin => admin.email === email);

    if(existingAdmin) {

        alert("Admin already exists");
        return;
    }

    let adminId =
    "ADMIN" + Math.floor(Math.random() * 100000);

    let admin = {

        id: adminId,

        name: name,

        email: email,

        password: password
    };

    admins.push(admin);

    localStorage.setItem(
        "admins",
        JSON.stringify(admins)
    );

    alert("Admin Signup Successful");

    window.location.href =
    "admin-login.html";
}



// ================= ADMIN LOGIN =================

function adminLogin() {

    let email =
    document.getElementById("adminLoginEmail").value;

    let password =
    document.getElementById("adminLoginPassword").value;

    let admins =
    JSON.parse(localStorage.getItem("admins"))
    || [];

    let admin =
    admins.find(
        a => a.email === email &&
        a.password === password
    );

    if(!admin) {

        alert("Invalid Admin Credentials");
        return;
    }

    localStorage.setItem(
        "currentAdmin",
        JSON.stringify(admin)
    );

    alert("Admin Login Successful");

    window.location.href =
    "admin.html";
}



// ================= CURRENT USER =================

let currentUser =
JSON.parse(localStorage.getItem("currentUser"));



// ================= USER DASHBOARD =================

if(currentUser) {

    let welcome =
    document.getElementById("welcome");

    if(welcome) {

        welcome.innerText =
        "Welcome " + currentUser.name;
    }

    let userId =
    document.getElementById("userId");

    if(userId) {

        userId.innerText =
        currentUser.id;
    }
}



// ================= ADD COMPLAINT =================

function addComplaint() {

    let title =
    document.getElementById("title").value;

    let department =
    document.getElementById("department").value;

    let description =
    document.getElementById("description").value;

    if(title === "" || description === "") {

        alert("Please fill all fields");
        return;
    }

    let complaints =
    JSON.parse(localStorage.getItem("complaints"))
    || [];

    let complaint = {

        complaintId:
        "CMP" + Math.floor(Math.random() * 100000),

        userId: currentUser.id,

        userName: currentUser.name,

        title: title,

        department: department,

        description: description,

        status: "Pending"
    };

    complaints.push(complaint);

    localStorage.setItem(
        "complaints",
        JSON.stringify(complaints)
    );

    alert("Complaint Submitted");

    window.location.href =
    "dashboard.html";
}



// ================= LOAD USER COMPLAINTS =================

function loadComplaints() {

    let list =
    document.getElementById("complaintList");

    if(!list || !currentUser) return;

    let complaints =
    JSON.parse(localStorage.getItem("complaints"))
    || [];

    let userComplaints =
    complaints.filter(
        c => c.userId === currentUser.id
    );

    let total =
    document.getElementById("totalComplaints");

    if(total) {

        total.innerText =
        userComplaints.length;
    }

    list.innerHTML = "";

    if(userComplaints.length === 0) {

        list.innerHTML =
        "<p>No complaints yet</p>";

        return;
    }

    userComplaints.forEach(c => {

        list.innerHTML += `

        <div class="complaint">

        <h3>${c.title}</h3>

        <p>
        <strong>Complaint ID:</strong>
        ${c.complaintId}
        </p>

        <p>
        <strong>Department:</strong>
        ${c.department}
        </p>

        <p>${c.description}</p>

        <p>
        <strong>Status:</strong>
        ${c.status}
        </p>

        </div>
        `;
    });
}

loadComplaints();



// ================= ADMIN DASHBOARD =================

let currentAdmin =
JSON.parse(localStorage.getItem("currentAdmin"));

let adminWelcome =
document.getElementById("adminWelcome");

if(currentAdmin && adminWelcome) {

    adminWelcome.innerText =
    "Welcome Admin " +
    currentAdmin.name;
}



// ================= ADMIN COMPLAINTS =================

function loadAdminComplaints() {

    let adminList =
    document.getElementById("adminComplaintList");

    if(!adminList) return;

    let complaints =
    JSON.parse(localStorage.getItem("complaints"))
    || [];

    adminList.innerHTML = "";

    if(complaints.length === 0) {

        adminList.innerHTML =
        "<p>No complaints found</p>";

        return;
    }

    complaints.forEach((c,index) => {

        adminList.innerHTML += `

        <div class="complaint">

        <h3>${c.title}</h3>

        <p>
        <strong>Complaint ID:</strong>
        ${c.complaintId}
        </p>

        <p>
        <strong>User:</strong>
        ${c.userName}
        </p>

        <p>
        <strong>Department:</strong>
        ${c.department}
        </p>

        <p>${c.description}</p>

        <p>
        <strong>Status:</strong>
        ${c.status}
        </p>

        <select
        onchange="updateStatus(${index}, this.value)">

        <option value="Pending">
        Pending
        </option>

        <option value="In Progress">
        In Progress
        </option>

        <option value="Resolved">
        Resolved
        </option>

        </select>

        </div>
        `;
    });
}

loadAdminComplaints();



// ================= UPDATE STATUS =================

function updateStatus(index, status) {

    let complaints =
    JSON.parse(localStorage.getItem("complaints"))
    || [];

    complaints[index].status = status;

    localStorage.setItem(
        "complaints",
        JSON.stringify(complaints)
    );

    alert("Status Updated");

    loadAdminComplaints();
}



// ================= USER LOGOUT =================

function logout() {

    localStorage.removeItem("currentUser");

    window.location.href =
    "home.html";
}



// ================= ADMIN LOGOUT =================

function adminLogout() {

    localStorage.removeItem("currentAdmin");

    window.location.href =
    "home.html";
}