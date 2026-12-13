import express from "express";

const app = express();

app.use(express.json());

const BOOK_SERVICE_URL = "http://localhost:8001";

const borrowRecords = [];

app.post("/borrow/:bookId", async (req, res) => {
    try {
        const bookId = req.params.bookId;

        // Call Python Book Service
        const response = await fetch(
            `${BOOK_SERVICE_URL}/books/${bookId}`
        );

        if (!response.ok) {
            return res.status(response.status).json({
                message: "Book not found"
            });
        }

        const book = await response.json();

        if (!book.available) {
            return res.status(409).json({
                message: "Book is not available"
            });
        }

        const record = {
            id: borrowRecords.length + 1,
            bookId: book.id,
            bookTitle: book.title,
            borrowedAt: new Date().toISOString()
        };

        borrowRecords.push(record);

        res.status(201).json(record);

    } catch (error) {
        res.status(503).json({
            message: "Book Service is unavailable"
        });
    }
});

app.get("/borrows", (req, res) => {
    res.json(borrowRecords);
});

app.listen(8002, () => {
    console.log("Borrow Service running on port 8002");
});
