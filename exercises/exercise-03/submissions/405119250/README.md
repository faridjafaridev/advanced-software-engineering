# Exercise 03 – Service Communication and Code Reusability

## Student Information

- Name: Javad Fazli
- Student ID: 405119250
- Course: Advanced Software Engineering
- Exercise: 03
- Previous exercise: 02 – Simple Web Service

## Description

This project extends the previous Python Flask web service with a second web service written in JavaScript using Node.js and Express. The consumer service retrieves student information from the original service through HTTP. Reusable functions are defined in a separate module, exported and imported into the consumer application.

## Architecture

```text
Browser -> Node.js / Express (8001) -> Python / Flask (8000)
                  |                          |
           studentUtils.js              Student list
```

The consumer does not store a duplicate student list. It requests JSON from Flask. The `getStudents` utility performs the HTTP request, while `countStudents` is an independent reusable utility that counts records.

## Requirements

- Python 3.9 or newer
- Node.js 18 or newer (a maintained LTS version is recommended)
- npm
- Internet access for dependency installation and Scalar documentation

## Repository Location

`exercises/exercise-03/submissions/405119250/`

## Running on Windows (PowerShell)

Open two terminals in the project root. Run each command separately.

Terminal 1:

```powershell
cd student-service
python -m pip install -r requirements.txt
python app.py
```

Terminal 2:

```powershell
cd consumer-service
npm.cmd install
node app.js
```

Alternatively, from the project root run `powershell -ExecutionPolicy Bypass -File .\run.ps1` to install dependencies and open both services in separate windows. Keep both windows open. Stop each service with Ctrl+C.

## API Endpoints

| Service | Method | URL | Description |
|---|---|---|---|
| Flask | GET | http://127.0.0.1:8000/ | Welcome message |
| Flask | GET | http://127.0.0.1:8000/students | Original student list |
| Flask | GET | http://127.0.0.1:8000/openapi.json | OpenAPI specification |
| Flask | GET | http://127.0.0.1:8000/scalar | Interactive documentation |
| Express | GET | http://127.0.0.1:8001/ | Welcome message |
| Express | GET | http://127.0.0.1:8001/students | Student list retrieved from Flask |
| Express | GET | http://127.0.0.1:8001/students/count | Number of students |

## Testing

Open the consumer `/students` endpoint in a browser. It should return the same three student records as the Flask endpoint. Open `/students/count` to receive `{"count":3}`. Stop Flask and retry either consumer data endpoint to verify the HTTP 502 error response. Restart Flask to restore the connection.

Run automated utility tests from `consumer-service` with `npm.cmd test` on Windows or `npm test` on other platforms. These tests use a mocked HTTP response and do not require a running Flask service.

## Code Reuse

```javascript
const { getStudents, countStudents } = require('./utils/studentUtils');
const students = await getStudents(); // inside an async function
const count = countStudents(students);
```

The utility module uses `module.exports` to expose both functions. The consumer imports them with `require`, avoiding repeated code.

## Conclusion

The project demonstrates interoperability between Python and JavaScript, REST API communication, JSON data exchange, modular programming, code reuse and basic error handling. Both services are intended for local educational use.
