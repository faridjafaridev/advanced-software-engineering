/*import { useState } from "react";
import "./App.css";

function App() {
  const [query, setQuery] = useState("");
  const [book, setBook] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function searchBook() {
    if (!query) {
      setError("لطفاً شناسه کتاب را وارد کنید");
      setBook(null);
      return;
    }

    setLoading(true);
    setError("");
    setBook(null);

    try {
      const response = await fetch(
        `http://127.0.0.1:8002/book/${query}`
      );

      if (!response.ok) {
        throw new Error("کتابی با این شناسه پیدا نشد");
      }

      const data = await response.json();
      setBook(data);

    } catch (err) {
      setError(err.message);

    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="container">

      <header className="header">
        <h1>کتابخانه من</h1>
        <p>سامانه جست‌وجو و مدیریت کتاب‌ها</p>
      </header>

      <main className="main-card">
        <div className="icon">📚</div>

        <h2>جست‌وجوی کتاب</h2>
        <p>شناسه کتاب موردنظر خود را وارد کنید.</p>

        <div className="search-box">
          <input
            type="number"
            placeholder="مثلاً 1"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />

          <button onClick={searchBook}>
            جست‌وجو
          </button>
        </div>

        {loading && <p>در حال دریافت اطلاعات...</p>}

        {error && <p className="error">{error}</p>}

        {book && (
          <div className="book-card">
            <h3>{book.name}</h3>
            <p>نویسنده: {book.author}</p>
            <p>
              وضعیت: {book.available ? "موجود است" : "موجود نیست"}
            </p>
          </div>
        )}
      </main>



    </div>
  );
}

export default App;*/

import { useState, useEffect } from "react";
import "./App.css";

function App() {
  const [query, setQuery] = useState("");
  const [books, setBooks] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const API_URL = "http://127.0.0.1:8002";

  async function getAllBooks() {
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_URL}/books`);

      if (!response.ok) {
        throw new Error("دریافت کتاب‌ها با مشکل مواجه شد");
      }

      const data = await response.json();
      setBooks(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function searchBook() {
    if (!query.trim()) {
      getAllBooks();
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await fetch(
        `${API_URL}/books/search?query=${encodeURIComponent(query)}`
      );

      if (!response.ok) {
        throw new Error("جست‌وجو با مشکل مواجه شد");
      }

      const data = await response.json();
      setBooks(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    getAllBooks();
  }, []);

  return (
    <div className="container">
      <header className="header">
        <h1>کتابخانه من</h1>
        <p>سامانه جست‌وجو و مدیریت کتاب‌ها</p>
      </header>

      <main className="main-card">
        <div className="icon">📚</div>

        <h2>جست‌وجوی کتاب</h2>
        <p>نام کتاب یا نویسنده موردنظر را وارد کنید.</p>

        <div className="search-box">
          <input
            type="text"
            placeholder="نام کتاب یا نویسنده..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") searchBook();
            }}
          />

          <button onClick={searchBook}>جست‌وجو</button>
          <button onClick={getAllBooks}>نمایش همه</button>
        </div>

        {loading && <p>در حال دریافت اطلاعات...</p>}

        {error && <p className="error">{error}</p>}

        <div className="books-list">
          {books.map((book) => (
            <div className="book-card" key={book.id}>
              <h3>{book.name}</h3>
              <p>نویسنده: {book.author}</p>
              <p>دسته‌بندی: {book.category}</p>
              <p>
                وضعیت: {book.available ? "موجود است" : "موجود نیست"}
              </p>
            </div>
          ))}

          {!loading && !error && books.length === 0 && (
            <p>کتابی پیدا نشد.</p>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
