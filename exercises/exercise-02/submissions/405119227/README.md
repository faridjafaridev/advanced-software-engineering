# Student GPA Calculator

A small student grade and GPA calculator built with **React** and **Vite**.

## Features

- Enter a student's name and student number.
- Add courses with a score from 0 to 20 and a unit count from 1 to 6.
- View the registered courses and remove a course.
- Calculate the unit-weighted average.
- Display a simple academic status based on the average.

## Requirements

- **Node.js 18 or newer** (Node.js 20 LTS is recommended).
- **npm**, which is included with Node.js.
- A modern web browser.

No database or backend is required.

## Installation and running

Open a terminal in the project directory and run:

```bash
npm install
npm run dev
```

Vite prints a local address, usually `http://localhost:5173`. Open it in your browser.

## Production build

Create a production build:

```bash
npm run build
```

Preview the production build locally:

```bash
npm run preview
```

## Project structure

```text
student-gpa-react/
├── src/
│   ├── classes/
│   │   ├── Grade.js
│   │   └── Student.js
│   ├── App.jsx
│   ├── App.css
│   └── main.jsx
├── index.html
├── package.json
└── README.md
```

## Main classes

### `Grade`

Represents one course and stores its name, score, and number of units.

### `Student`

Stores student information and manages the student's grades. Its methods add grades, calculate the weighted average, and determine the academic status.

## GPA formula

The application uses a unit-weighted average:

```text
Weighted average = sum(course score * course units) / sum(course units)
```

An average of 10 or higher is displayed as **Accepted**; a lower average is displayed as needing more effort.

## Technologies

- React
- JavaScript (ES modules and classes)
- Vite
- CSS

## Note

Student and course data are held in the application's React state. They are not stored in a database. The application starts with sample courses so that the result is visible immediately.
