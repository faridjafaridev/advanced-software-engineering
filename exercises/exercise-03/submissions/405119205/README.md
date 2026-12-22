## Academic Information

| Field | Value |
|---|---|
| Student Name | Seyed Behrad Mousavi |
| Student Number | 405119205 |
| University | Islamic Azad University |
| Course | Advanced Software Engineering (مهندسی نرم‌افزار پیشرفته) |
| Class Schedule | Mondays, 12:30 PM – 3:00 PM |
| Degree | Master's Degree – Software Engineering |

---

# HomeFix Feedback Service (Exercise 3)

A cross-language feedback service for the HomeFix application. The API is implemented in **C# / ASP.NET Core (.NET 10)** and integrates over HTTP with the existing Python services from Exercise 2. Feedback data is stored in its own SQLite database. Reusable rating-statistics logic is implemented in a separate .NET class library.

## Architecture

```mermaid
flowchart LR
    Client[HTTP Client]
    API[HomeFix.Feedback.Api\nASP.NET Core / C#]
    Identity[Identity Service\nPython / Exercise 2]
    Booking[Booking Management\nPython / Exercise 2]
    DB[(Feedback SQLite DB)]
    Utilities[HomeFix.Utilities\nFeedbackStatisticsCalculator]

    Client --> API
    API -->|Verify Bearer token| Identity
    API -->|Get booking / verify ownership| Booking
    API --> DB
    API --> Utilities
```

The Feedback API does not share a database with the Python services and does not decode JWTs itself. It forwards the caller's Bearer token to the Identity and Booking services. The Booking service remains responsible for confirming that the booking belongs to the authenticated customer.

### Projects

| Project | Responsibility |
|---|---|
| `HomeFix.Feedback.Api` | ASP.NET Core Web API, HTTP clients, feedback business logic, EF Core persistence |
| `HomeFix.Utilities` | Reusable feedback statistics calculator and result model |
| `HomeFix.Feedback.Tests` | Unit, HTTP-client, database, and API integration tests; real cross-language E2E script |

## Requirements

- .NET 10 SDK
- Python 3 (Python 3.13 was used for the E2E verification)
- PowerShell 7+ for the E2E script
- Git, with the Exercise 2 branch available locally as `exercise-02`

The Exercise 2 Python services and their dependencies must be available for a normal multi-service run. The E2E script obtains the Exercise 2 source using `git archive exercise-02` and starts isolated copies, so it does not modify Exercise 2 files or databases.

## Configuration

The API can be configured through environment variables:

| Variable | Default | Description |
|---|---|---|
| `IDENTITY_SERVICE_URL` | `http://127.0.0.1:5003` | Base URL of the Python Identity Service |
| `BOOKING_SERVICE_URL` | `http://127.0.0.1:5002` | Base URL of the Python Booking Management service |
| `Feedback__DatabasePath` | `instance/feedback.db` under the API content root | SQLite database path; absolute paths are supported |
| `ASPNETCORE_URLS` | ASP.NET Core default | URL(s) on which the API listens |

The typed HTTP clients use a 10-second request timeout. The E2E script assigns four free ports dynamically and configures all service URLs accordingly.

## Run the API

Start the Exercise 2 Identity and Booking services first, using their own setup instructions. By default, the Identity service should be reachable at `http://127.0.0.1:5003` and Booking Management at `http://127.0.0.1:5002`.

From the Exercise 3 submission directory:

```powershell
dotnet restore .\HomeFix.Feedback.sln
dotnet tool restore
dotnet tool run dotnet-ef database update --project .\HomeFix.Feedback.Api
```

Then start the API:

```powershell
$env:IDENTITY_SERVICE_URL = 'http://127.0.0.1:5003'
$env:BOOKING_SERVICE_URL = 'http://127.0.0.1:5002'
$env:ASPNETCORE_URLS = 'http://127.0.0.1:5004'
dotnet run --project .\HomeFix.Feedback.Api --no-launch-profile
```

The OpenAPI document is available at `http://127.0.0.1:5004/openapi/v1.json` when the API is running in Development.

## HTTP API

All paths below are relative to the Feedback API base URL.

| Method | Endpoint | Access | Description |
|---|---|---|---|
| `POST` | `/api/feedback` | CUSTOMER | Create feedback for an owned, completed booking |
| `GET` | `/api/feedback/my` | CUSTOMER | Retrieve the authenticated customer's feedback |
| `GET` | `/api/feedback/services?serviceName={name}&page=1&pageSize=20` | Public | Retrieve service feedback, aggregate rating statistics, and paginated entries |

### Business rules

- Only users with the `CUSTOMER` role can submit feedback.
- A customer can submit feedback only for a booking they own.
- The booking must have `COMPLETED` status.
- A booking can have at most one feedback entry.
- Rating must be an integer from 1 through 5.
- Comment is optional and limited to 500 characters.
- The database enforces the unique booking-code constraint and rating/comment constraints as well as application-level validation.
- Public service feedback responses do not expose customer IDs, email addresses, phone numbers, booking codes, or authentication tokens.
- Public aggregate statistics are calculated across all matching feedback entries; pagination applies only to the returned entries. `pageSize` is limited to 100.

## Reusable utilities

`HomeFix.Utilities` contains `FeedbackStatisticsCalculator`, a pure reusable utility used by the Feedback API at runtime. It calculates:

- Total review count
- Average rating (rounded to two decimal places using `MidpointRounding.AwayFromZero`)
- Count distribution for one-, two-, three-, four-, and five-star ratings

The calculator handles null or empty input as zero statistics and rejects ratings outside the range 1–5.

## Tests

Run the complete .NET test suite from the submission directory:

```powershell
dotnet test .\HomeFix.Feedback.sln --no-restore
```

The verified suite contains 75 tests covering the utility calculator, HTTP clients, persistence constraints, and API behavior.

### Real cross-language E2E test

The script at `HomeFix.Feedback.Tests/E2e/HomeFixFeedback.E2e.ps1` starts temporary, isolated instances of the three Exercise 2 Python services and the C# Feedback API. It creates a temporary SQLite database, runs ten end-to-end scenarios, then stops its child processes and removes the temporary directory after a successful run.

Run from the repository root in PowerShell 7+:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
& ".\exercises\exercise-03\submissions\405119205\HomeFix.Feedback.Tests\E2e\HomeFixFeedback.E2e.ps1"
```

The local Git branch `exercise-02` must exist because the script extracts it with `git archive`. The script selects free ports dynamically. On failure, it preserves the temporary directory and process logs and reports their location.

The ten scenarios cover successful creation and persistence, booking ownership, incomplete bookings, duplicate submissions, role restrictions, invalid ratings, aggregate statistics, pagination, public-response privacy, and Booking-service dependency failure.

## Database and migrations

EF Core migrations are stored in `HomeFix.Feedback.Api/Migrations`. The database is independent from all Exercise 2 databases. By default it is created at `HomeFix.Feedback.Api/instance/feedback.db`; configure `Feedback__DatabasePath` to use another location.

## Scope and separation from Exercise 2

Exercise 2 remains unchanged. Exercise 3 adds a C# service that consumes the existing Python Identity and Booking HTTP APIs and owns its feedback persistence. `HomeFix.Utilities` is a separate class library referenced by the API and used in production request handling, rather than being test-only code.
