import { useEffect, useState } from "react";
import "./App.css";

const BOOK_URL = "http://127.0.0.1:8001";
const USER_URL = "http://127.0.0.1:8002";
const BORROW_URL = "http://127.0.0.1:8003";

function App() {
  const [activeTab, setActiveTab] = useState("books");
  const [books, setBooks] = useState([]);
  const [users, setUsers] = useState([]);
  const [borrowings, setBorrowings] = useState([]);
  const [userId, setUserId] = useState("");
  const [bookId, setBookId] = useState("");
  const [message, setMessage] = useState("");

  async function loadData() {
    try {
      const [bookRes, userRes, borrowingRes] = await Promise.all([
        fetch(`${BOOK_URL}/books`),
        fetch(`${USER_URL}/users`),
        fetch(`${BORROW_URL}/borrowings`),
      ]);

      if (!bookRes.ok || !userRes.ok || !borrowingRes.ok) {
        throw new Error("خطا در دریافت اطلاعات");
      }

      setBooks(await bookRes.json());
      setUsers(await userRes.json());
      setBorrowings(await borrowingRes.json());
    } catch (error) {
      setMessage("ارتباط با یکی از سرویس‌ها برقرار نشد.");
    }
  }

  useEffect(() => {
    loadData();
  }, []);
  useEffect(() => {
    if (!message) return;
  
    const timer = setTimeout(() => {
      setMessage("");
    }, 6000);
  
    return () => clearTimeout(timer);
  }, [message]);

  async function borrowBook(event) {
    event.preventDefault();
    setMessage("");

    try {
      const response = await fetch(`${BORROW_URL}/borrowings`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          id: Date.now(),
          user_id: Number(userId),
          book_id: Number(bookId),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "ثبت امانت ناموفق بود");
      }

      setMessage("کتاب با موفقیت امانت داده شد.");
      setUserId("");
      setBookId("");
      await loadData();
    } catch (error) {
      setMessage(error.message);
    }
  }

  async function returnBook(id) {
    setMessage("");

    try {
      const response = await fetch(`${BORROW_URL}/borrowings/${id}/return`, {
        method: "POST",
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "بازگرداندن کتاب ناموفق بود");
      }

      setMessage("کتاب با موفقیت بازگردانده شد.");
      await loadData();
    } catch (error) {
      setMessage(error.message);
    }
  }

  return (
    <div className="app" dir="rtl">
      <header className="header">
        <h1>سیستم مدیریت کتابخانه</h1>
        <p>مدیریت کتاب‌ها، کاربران و امانت‌ها</p>
      </header>

      <nav className="navigation">
      <button className={activeTab === "books" ? "selected" : ""} 
            onClick={() => setActiveTab("books")}>کتاب‌ها</button>
      <button className={activeTab === "users" ? "selected" : ""} 
            onClick={() => setActiveTab("users")}>کاربران</button>
      <button className={activeTab === "borrowings" ? "selected" : ""} 
            onClick={() => setActiveTab("borrowings")}>امانت‌ها</button>
      </nav>

      <main className="content">
      {message && (
      <div className={`message-box ${message.includes("موفقیت") ? "success" : "error"}`}>
      <span>{message.includes("موفقیت") ? "✓" : "!"}</span>
          {message}
      </div>
         )}

        {activeTab === "books" && (
          <>
            <h2>مدیریت کتاب‌ها</h2>
            {books.map((book) => (
              <div className="book-card" key={book.id}>
                <h3>{book.title}</h3>
                <p>نویسنده: {book.author}</p>
                <p>دسته‌بندی: {book.category}</p>
                <p>وضعیت: {book.available ? "موجود" : "امانت داده شده"}</p>
              </div>
            ))}
          </>
        )}

        {activeTab === "users" && (
          <>
            <h2>مدیریت کاربران</h2>
            {users.map((user) => (
              <div className="book-card" key={user.id}>
                <h3>{user.name}</h3>
                <p>ایمیل: {user.email}</p>
                <p>تلفن: {user.phone}</p>
              </div>
            ))}
          </>
        )}

        {activeTab === "borrowings" && (
          <>
            <h2>ثبت امانت کتاب</h2>

           
<form onSubmit={borrowBook} className="borrowing-form">
  <div className="form-group">
    <label>انتخاب کاربر</label>
    <select
      value={userId}
      onChange={(e) => setUserId(e.target.value)}
      required
    >
      <option value="">انتخاب کنید</option>
      {users.map((user) => (
        <option key={user.id} value={user.id}>
          {user.name}
        </option>
      ))}
    </select>
  </div>

  <div className="form-group">
    <label>انتخاب کتاب</label>
    <select
      value={bookId}
      onChange={(e) => setBookId(e.target.value)}
      required
    >
      <option value="">انتخاب کنید</option>
      {books.filter((book) => book.available).map((book) => (
        <option key={book.id} value={book.id}>
          {book.title}
        </option>
      ))}
    </select>
  </div>

  <button type="submit">ثبت امانت</button>
</form>


            <h2>فهرست امانت‌ها</h2>

            {borrowings.length === 0 ? (
              <p>هنوز امانتی ثبت نشده است.</p>
            ) : (
  
          borrowings.map((item) => (
   <div className="borrowing-card" key={item.id}>
           <p>شناسه امانت: {item.id}</p>
           <p>شناسه کاربر: {item.user_id}</p>
           <p>شناسه کتاب: {item.book_id}</p>

            <span className={`status ${item.status === "active" ? "active" : "returned"}`}>
                {item.status === "active" ? "امانت فعال" : "بازگردانده شده"}
            </span>

    {item.status === "active" && (
      <button onClick={() => returnBook(item.id)}>
        بازگرداندن کتاب
      </button>
    )}
   </div>
          ))

            )}
          </>
        )}
      </main>
    </div>
  );
}

export default App;