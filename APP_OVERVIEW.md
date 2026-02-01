# Chicken Traceability System - Application Overview

## 1. Project Overview
The **Chicken Traceability System** is a web-based application designed to manage and track poultry production batches across varying farms and houses. It ensures traceability from the farm level down to specific production batches and provides integration with network printers for labeling.

## 2. Technology Stack & Languages

### **Programming Languages**
*   **Python (3.x)**: The core backend language logic.
*   **HTML5 / CSS3**: Front-end structure and styling.
*   **JavaScript**: Client-side logic for dynamic interactions (not heavily used in the core logic seen so far, but likely present in templates).
*   **SQL**: Database query language (abstracted via SQLAlchemy).

### **Frameworks & Libraries**
*   **Flask (Unknown Version)**: The web micro-framework handling HTTP requests and routing.
*   **SQLAlchemy**: Object Relational Mapper (ORM) for database interactions.
*   **Flask-Login**: Manages user session management (Login/Logout/Access Control).
*   **Flask-Bcrypt**: Handles secure password hashing.
*   **SocketIO**: (Imported in `extensions.py`) Likely used for real-time communication (e.g., status updates), though primarily HTTP is used in the seen routes.

## 3. Architecture & File Structure

The application follows a **Model-View-Controller (MVC)** design pattern:

*   **Models (`models.py`)**: Defines the database schema.
*   **Views/Controllers (`routes.py`)**: Handles the business logic and renders HTML templates.
*   **Services (`printer_service.py`)**: Specialized logic for hardware interaction.

### **Key Files**
*   **`app.py`**: The entry point. Initializes the Flask app, database, and extensions.
*   **`models.py`**: Contains the database classes (`User`, `Farm`, `House`, `Batch`, `Report`).
*   **`routes.py`**: Contains all the web routes and API endpoints.
*   **`printer_service.py`**: A custom module for sending ZPL commands to network printers via TCP/IP.
*   **`extensions.py`**: Centralizes Flask extension initialization to avoid circular imports.
*   **`site.db`**: The SQLite database file.

## 4. Database Schema

The system uses a Relational Database (SQLite) with the following key entities:

*   **User**: Accounts with roles (`admin`, `supervisor`, `operator`).
*   **Farm**: Represents a physical location.
*   **House**: Represents a specific coop within a farm. 
*   **Batch**: A specific production run. Linked to a Farm and House, with a unique `batch_id`.
*   **Report**: Records operational events, specifically print jobs and status logs.

## 5. API & Routing

The application uses standard **HTTP REST-like** routing provided by Flask.

### **Web Pages (Server-Side Rendered)**
These routes return HTML pages to the browser:
*   `GET /` or `/dashboard`: Main dashboard showing recent batches.
*   `GET/POST /login`: User authentication.
*   `GET /logout`: Ends user session.
*   `GET/POST /add_batch`: Form to create a new production batch.
*   `GET/POST /track`: Search interface to find batch history.
*   `GET /reports`: View production history filtered by farm or date.
*   `GET /admin`: Administrative panel for managing farms and users.

### **Internal API Endpoints**
These endpoints return **JSON** and are likely used by frontend JavaScript or external tools:

*   **`POST /api/print`**
    *   **Purpose**: Sends a print command to the configured network printer.
    *   **Payload**: `{"text": "ZPL_CODE", "batch_id": "..."}`
    *   **Logic**: Calls `printer.print_label()`, logs the action to the `Report` table, and returns success/failure.

*   **`GET /api/status`**
    *   **Purpose**: Checks the connectivity status of the printer.
    *   **Response**: `{"ok": true, "status": "Ready"}` or `{"status": "Offline"}`.

*   **`POST /api/simulate`**
    *   **Purpose**: Toggles "Simulation Mode" for the printer service (Super Admin only).
    *   **Payload**: `{"simulate": true/false}`

## 6. Hardware Integration

*   **Protocol**: TCP/IP (Raw Socket).
*   **Module**: `printer_service.py`
*   **Function**: The app opens a socket connection to a specific IP (`192.168.1.100` default) and Port (`9100`) to send raw data (typically ZPL - Zebra Programming Language).
*   **Simulation**: Includes a simulation mode to test logic without a physical printer connected.
