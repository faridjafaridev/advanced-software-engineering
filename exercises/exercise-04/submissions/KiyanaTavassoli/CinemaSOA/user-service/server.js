
const express = require("express");
const cors = require("cors");

const app = express();

app.use(cors());
app.use(express.json());

let users = [
    {
        id: 1,
        name: "Kiyana",
        email: "kiyanatavassoli99@gmail.com",
        password: "123456"
    },
    {
        id: 2,
        name: "Sara",
        email: "sara@example.com",
        password: "654321"
    }
];

app.get("/api/users", (req, res) => {
    res.json(
        users.map(({ password, ...user }) => user)
    );
});

app.get("/api/users/:id", (req, res) => {
    const user = users.find(
        u => u.id === Number(req.params.id)
    );

    if (!user) {
        return res.status(404).json({
            message: "User not found"
        });
    }

    const { password, ...safeUser } = user;

    res.json(safeUser);
});

app.post("/api/users", (req, res) => {
    const { name, email, password } = req.body;

    if (!name || !email || !password) {
        return res.status(400).json({
            message: "All fields are required"
        });
    }

    const exists = users.some(u => u.email === email);

    if (exists) {
        return res.status(409).json({
            message: "Email already exists"
        });
    }

    const newUser = {
        id: users.length
            ? Math.max(...users.map(u => u.id)) + 1
            : 1,
        name,
        email,
        password
    };

    users.push(newUser);

    const { password: hidden, ...safeUser } = newUser;

    res.status(201).json({
        message: "User registered successfully",
        user: safeUser
    });
});

app.post("/api/users/login", (req, res) => {
    const { email, password } = req.body;

    const user = users.find(
        u => u.email === email && u.password === password
    );

    if (!user) {
        return res.status(401).json({
            message: "Invalid email or password"
        });
    }

    const { password: hidden, ...safeUser } = user;

    res.json({
        message: "Login successful",
        user: safeUser
    });
});

app.put("/api/users/:id", (req, res) => {
    const user = users.find(
        u => u.id === Number(req.params.id)
    );

    if (!user) {
        return res.status(404).json({
            message: "User not found"
        });
    }

    const { name, email } = req.body;

    if (name) user.name = name;
    if (email) user.email = email;

    const { password, ...safeUser } = user;

    res.json({
        message: "User updated successfully",
        user: safeUser
    });
});

app.listen(3000, () => {
    console.log("User Service running on port 3000");
});
