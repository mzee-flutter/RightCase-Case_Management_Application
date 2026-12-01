# RightCase

A full-stack legal case management application built with Flutter. RightCase helps
advocates and legal professionals manage clients, track case proceedings, scan
daily cause lists, access official court portals, and organize certified copies
and case documents from a single workspace.

## Screenshots

| Practice dashboard | Navigation drawer |
| --- | --- |
| ![Practice dashboard overview](screenshots/01_home_page.jpg) | ![Side navigation drawer](screenshots/07_drawer.jpg) |
| Client directory | Active cases list |
| ![Client management directory](screenshots/02_clients_page.jpg) | ![Cases overview list](screenshots/03_cases_page.jpg) |
| Case details — Overview | Case details — Proceedings |
| ![Case details overview screen](screenshots/04_case_detail(1).jpg) | ![Case details proceedings log](screenshots/05_case_detail(2).jpg) |
| Certified case copies | Digital case files |
| ![Certified case copies tracker](screenshots/09_case_copies.jpg) | ![Case files and documents](screenshots/12_case_files.jpg) |
| Integrated court portal | Cause list scanner |
| ![Official court portal access](screenshots/08_court_portal.jpg) | ![Automated cause list scanner](screenshots/10_cause_list_scanner.jpg) |
| Hearing calendar | Alerts & notifications |
| ![Upcoming hearings calendar](screenshots/06_calander_page.jpg) | ![Case alerts and reminders](screenshots/11_notification_page.jpg) |

### Video walkthrough

https://github.com/user-attachments/assets/f30cb0f4-c5ff-4ee1-af23-360cc8c67635

## Core Capabilities

- **Case & Proceeding Lifecycle:** Track case numbers, court benches, opposing counsel, stage history, and next hearing dates.
- **Client Management:** Maintain structured client records linked directly to active and closed matters.
- **Cause List Scanner:** Parse and match advocate names or case numbers against daily court cause lists.
- **Court Portal Integration:** Built-in portal view for checking live case status and judicial updates without context switching.
- **Document & Copy Management:** Separate tracking for certified court copies (`case_copies`) and general legal briefs/attachments (`case_files`).
- **Hearing Calendar & Reminders:** Date-indexed hearing schedule paired with automated deadline and appearance alerts.

## Architecture & Design Decisions

### Monorepo Separation
The repository is split into decoupled `frontend/` and `backend/` boundaries so the Flutter client and server API can evolve, test, and deploy independently.

### UI & Layout Conventions
- **Card-First Information Hierarchy:** Dense legal metadata (case titles, court names, next dates, and status badges) is encapsulated in scannable summary cards with clear visual weight.
- **Progressive Disclosure:** High-level lists (`Clients`, `Cases`) surface essential identifiers first, while multi-part detail screens separate static metadata (`Overview`) from chronological updates (`Proceedings`).
- **Unified Navigation Shell:** A persistent drawer and dashboard quick-actions keep primary workflows (Scanner, Court Portal, Calendar) within one interaction.
- **Responsive Layouts:** Adaptive spacing and bounded containers ensure consistent rendering across mobile handsets, tablets, and web viewports.

## API Conventions

The backend exposes a RESTful JSON interface following predictable resource and response conventions:

### Base Path & Versioning
All endpoints are namespaced under `/api/v1/` using plural kebab-case nouns:

| Resource | Endpoints | Purpose |
| --- | --- | --- |
| Auth | `POST /api/v1/auth/login`, `POST /api/v1/auth/refresh` | Token issuance and session renewal |
| Clients | `GET, POST /api/v1/clients`, `GET, PATCH, DELETE /api/v1/clients/:id` | Client directory CRUD |
| Cases | `GET, POST /api/v1/cases`, `GET, PATCH /api/v1/cases/:id` | Case records and status updates |
| Proceedings | `GET, POST /api/v1/cases/:id/proceedings` | Chronological hearing entries |
| Documents | `GET, POST /api/v1/cases/:id/files`, `GET, POST /api/v1/cases/:id/copies` | Case attachments and certified copy tracking |
| Cause List | `POST /api/v1/cause-list/scan` | Docket parsing and case matching |

### Request & Response Standards
- **Authentication:** Protected routes require a `Bearer <token>` header.
- **Standard Envelope:** All responses return a consistent JSON structure:
  ```json
  {
    "success": true,
    "message": "Cases retrieved successfully",
    "data": [],
    "meta": {
      "page": 1,
      "limit": 20,
      "total": 142
    }
  }
  ```
- **Error Handling:** Non-2xx responses return standard HTTP status codes (`400`, `401`, `403`, `404`, `422`, `500`) with actionable error details:
  ```json
  {
    "success": false,
    "error": {
      "code": "VALIDATION_ERROR",
      "message": "Next hearing date must be a valid ISO-8601 date"
    }
  }
  ```
- **Filtering & Pagination:** Collection endpoints support `?page=1&limit=20&search=<query>&status=<status>` query parameters.

## Project Structure

```text
RightCase-Case_Management_Application/
├── frontend/               # Flutter cross-platform application
│   ├── lib/                # UI screens, widgets, models, and API services
│   └── pubspec.yaml        # Flutter dependencies and asset configuration
├── backend/                # Server-side REST API and business logic
└── screenshots/            # Framed application previews for documentation
```

## Getting Started

### Prerequisites
- Flutter SDK (`>= 3.x`)
- Dart SDK (`>= 3.x`)
- Backend runtime & database configured (see `backend/`)

### 1. Clone the repository
```bash
git clone https://github.com
cd RightCase-Case_Management_Application
```

### 2. Configure and run the backend
```bash
cd backend
cp .env.example .env
# Update environment variables (database URI, JWT secret, port)
```

### 3. Configure and run the Flutter frontend
```bash
cd ../frontend
flutter pub get
flutter run
```
