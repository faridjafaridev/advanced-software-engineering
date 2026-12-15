const express = require("express");

const app = express();
app.use(express.json());

const PRODUCT_SERVICE_URL =
  process.env.PRODUCT_SERVICE_URL || "http://127.0.0.1:8000";

const orders = [];
let nextOrderId = 1;

app.get("/health", (req, res) => {
  res.json({ service: "order-service", status: "running" });
});

app.post("/orders", async (req, res) => {
  const productId = Number(req.body.product_id);
  const quantity = Number(req.body.quantity);

  if (!Number.isInteger(productId) || !Number.isInteger(quantity) || quantity <= 0) {
    return res.status(400).json({
      error: "product_id and a positive integer quantity are required"
    });
  }

  try {
    // The Order Service obtains product data from the independent Product Service.
    const response = await fetch(`${PRODUCT_SERVICE_URL}/products/${productId}`);

    if (response.status === 404) {
      return res.status(404).json({ error: "Product does not exist" });
    }

    if (!response.ok) {
      return res.status(502).json({ error: "Product Service returned an error" });
    }

    const product = await response.json();

    if (quantity > product.stock) {
      return res.status(400).json({
        error: "Not enough stock",
        available_stock: product.stock
      });
    }

    const order = {
      order_id: nextOrderId++,
      product_id: product.id,
      product_name: product.name,
      quantity,
      unit_price: product.price,
      total_price: product.price * quantity,
      status: "accepted"
    };

    orders.push(order);
    return res.status(201).json(order);
  } catch (error) {
    return res.status(503).json({
      error: "Could not connect to Product Service",
      detail: error.message
    });
  }
});

app.get("/orders", (req, res) => {
  res.json(orders);
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`Order Service is running on http://127.0.0.1:${PORT}`);
});
