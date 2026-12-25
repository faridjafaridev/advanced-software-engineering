const express = require("express");

const app = express();

app.use(express.json());

app.post("/calculate", (req, res) => {

    const { price, quantity } = req.body;

    const total = price * quantity;

    const discount = total * 0.10;

    const finalPrice = total - discount;

    res.json({
        price: price,
        quantity: quantity,
        total: total,
        discount: discount,
        finalPrice: finalPrice
    });

});

app.listen(3000, () => {
    console.log("Pricing Service is running on port 3000");
});