
const express = require("express");
const db = require("./database");

const app = express();
const PORT = 3000;

app.use(express.json());

// Add initial products only when the database is empty
const productCount = db.prepare(
    "SELECT COUNT(*) AS count FROM products"
).get();

if (productCount.count === 0) {
    const insertProduct = db.prepare(
        "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)"
    );

    insertProduct.run("Laptop", 1000, 10);
    insertProduct.run("Mouse", 200, 20);
}

// Get all products
app.get("/products", (req, res) => {
    const products = db.prepare(
        "SELECT * FROM products"
    ).all();

    res.json(products);
});

// Get one product
app.get("/products/:id", (req, res) => {
    const product = db.prepare(
        "SELECT * FROM products WHERE id = ?"
    ).get(req.params.id);

    if (!product) {
        return res.status(404).json({
            message: "Product not found"
        });
    }

    res.json(product);
});

// Add a new product
app.post("/products", (req, res) => {
    const { name, price, stock } = req.body;

    if (
        typeof name !== "string" ||
        !name.trim() ||
        typeof price !== "number" ||
        !Number.isFinite(price) ||
        price <= 0 ||
        !Number.isInteger(stock) ||
        stock < 0
    ) {
        return res.status(400).json({
            message: "Invalid product data"
        });
    }

    const result = db.prepare(
        "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)"
    ).run(name.trim(), price, stock);

    const newProduct = db.prepare(
        "SELECT * FROM products WHERE id = ?"
    ).get(result.lastInsertRowid);

    res.status(201).json(newProduct);
});

// Update a product
app.put("/products/:id", (req, res) => {
    const product = db.prepare(
        "SELECT * FROM products WHERE id = ?"
    ).get(req.params.id);

    if (!product) {
        return res.status(404).json({
            message: "Product not found"
        });
    }

    const { name, price, stock } = req.body;

    const newName = name !== undefined ? name : product.name;
    const newPrice = price !== undefined ? price : product.price;
    const newStock = stock !== undefined ? stock : product.stock;

    if (
        typeof newName !== "string" ||
        !newName.trim() ||
        typeof newPrice !== "number" ||
        !Number.isFinite(newPrice) ||
        newPrice <= 0 ||
        !Number.isInteger(newStock) ||
        newStock < 0
    ) {
        return res.status(400).json({
            message: "Invalid product data"
        });
    }

    db.prepare(`
        UPDATE products
        SET name = ?, price = ?, stock = ?
        WHERE id = ?
    `).run(newName.trim(), newPrice, newStock, req.params.id);

    const updatedProduct = db.prepare(
        "SELECT * FROM products WHERE id = ?"
    ).get(req.params.id);

    res.json({
        message: "Product updated successfully",
        product: updatedProduct
    });
});

// Reduce product stock
app.patch("/products/:id/stock", (req, res) => {
    const { quantity } = req.body;

    if (!Number.isInteger(quantity) || quantity <= 0) {
        return res.status(400).json({
            message: "Quantity must be a positive integer"
        });
    }

    const result = db.prepare(`
        UPDATE products
        SET stock = stock - ?
        WHERE id = ? AND stock >= ?
    `).run(quantity, req.params.id, quantity);

    if (result.changes === 0) {
        const product = db.prepare(
            "SELECT * FROM products WHERE id = ?"
        ).get(req.params.id);

        if (!product) {
            return res.status(404).json({
                message: "Product not found"
            });
        }

        return res.status(400).json({
            message: "Not enough stock"
        });
    }

    const updatedProduct = db.prepare(
        "SELECT * FROM products WHERE id = ?"
    ).get(req.params.id);

    res.json({
        message: "Stock updated successfully",
        product: updatedProduct
    });
});

app.listen(PORT, () => {
    console.log(`Product Service is running on port ${PORT}`);
});
