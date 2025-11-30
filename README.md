# Smart Task Analyzer

## Overview

This project implements a Smart Task Analyzer, a mini-application that intelligently scores and prioritizes tasks based on multiple factors. It helps users identify which tasks they should work on first. The application consists of a Django backend (Python) providing a REST API and a frontend (HTML, CSS, JavaScript) for user interaction. **Tasks submitted via the frontend are now saved persistently to the SQLite database.**

## Project Structure

```
task-analyzer/
├── backend/                  # Main Django Project Folder
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── tasks/                    # Your App Folder
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py             # Database structure
│   ├── scoring.py            # Custom algorithm
│   ├── tests.py              # Unit tests
│   ├── urls.py               # App-specific URLs
│   └── views.py              # API Logic
├── frontend/                 # Frontend Files
│   ├── index.html
│   ├── styles.css
│   └── script.js
├── manage.py
├── db.sqlite3
└── requirements.txt
```

## Setup Instructions

Follow these steps to get the application running locally:

1.  **Clone the repository:**
    ```bash
    git clone <your-repository-url>
    cd task-analyzer
    ```
2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    # On Windows:
    .\venv\Scripts\activate
    # On macOS/Linux:
    source venv/bin/activate
    ```
3.  **Install Python dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
4.  **Apply database migrations:**
    ```bash
    python manage.py makemigrations
    python manage.py migrate
    ```
5.  **Create a Django Superuser (for Admin access):**
    ```bash
    python manage.py createsuperuser
    ```
    Follow the prompts to create a username and password. This will allow you to access the Django admin interface.

6.  **Run the Django backend server:**
    ```bash
    python manage.py runserver
    ```
    Keep this terminal window open and running. The backend must be active for the frontend to work.

7.  **Open the frontend:**
    Navigate to `frontend/index.html` in your web browser. Due to browser security policies (CORS), opening this file directly requires specific CORS configuration on the backend (already handled). The frontend will communicate with the Django server running on `http://127.0.0.1:8000/`.

## Application Usage

The application provides an interface to add, analyze, and manage tasks.

### Input Section (Left Side)
You can add tasks in two ways:
1.  **Individual Task Form:** Fill in the `Title`, `Due Date`, `Estimated Hours`, `Importance`, and `Dependencies`. Click "Add Task" to add it to a local list. These tasks will be included when you click "Analyze Tasks".
2.  **Bulk JSON Input:** Paste a JSON array of tasks into the textarea. Example format:
    ```json
    [
      { "title": "Task A", "due_date": "2025-12-01", "estimated_hours": 3, "importance": 8, "dependencies": [] },
      { "id": 10, "title": "Task B", "due_date": "2025-11-28", "estimated_hours": 2, "importance": 9, "dependencies": [] }
    ]
    ```
    *(Note: You can include an `id` field if you want to reference dependencies.)*

### Actions
*   **"Analyze Tasks" Button:** This button sends all tasks (from individual input or bulk JSON) to the backend API (`/api/tasks/analyze/`) for scoring and sorting. **These tasks are saved to the database.**
*   **"Show Suggested Tasks" Button:** This button makes a `GET` request to `/api/tasks/suggest/` to fetch the top 3 highest-priority tasks currently stored in the database and displays them.
*   **Sorting Strategy Dropdown:** Select a strategy ("Smart Balance", "Fastest Wins", "High Impact", "Deadline Driven") to re-sort the displayed tasks.

### Output Section (Right Side)
The "Prioritized Tasks" section displays the results. Each task card shows:
*   Task `title` and calculated `Score`.
*   `Due Date`, `Estimated Hours`, `Importance`, and `Dependencies`.
*   An `Explanation` of how its score was derived.
*   A visual priority indicator (color-coded border: High/Red, Medium/Orange, Low/Green).
*   **"Finished (Delete)" Button:** Click this button on a task card to mark it as finished and delete it from the database. The task list will then refresh.

## Algorithm Explanation

The core of this application is the `calculate_task_score` function in `tasks/scoring.py`. This function assigns a numerical priority score to each task, with a higher score indicating higher priority. The algorithm intelligently weighs the following factors:

*   **Urgency:**
    *   Past-due tasks receive a significant boost in score, proportional to how many days overdue they are, multiplied by a `past_due_multiplier`.
    *   Tasks due within a `near_due_threshold_days` (e.g., 3 days) also get an increased score, with closer tasks receiving a higher boost.
    *   Tasks far in the future receive a slight negative adjustment to their score, helping to deprioritize them naturally without making them irrelevant.
    *   Tasks with invalid or missing due dates do not contribute to the urgency score.
*   **Importance:**
    *   The user-provided `importance` rating (1-10 scale) is directly multiplied by an `importance_weight`. A higher importance naturally leads to a higher score.
*   **Effort (Quick Wins):**
    *   Tasks with `estimated_hours` less than or equal to a `quick_win_effort_hours` threshold receive a `quick_win_bonus`. This encourages prioritizing tasks that can be completed quickly.
    *   Tasks requiring more effort than the `quick_win_effort_hours` incur a slight penalty, proportional to the excess effort, multiplied by an `effort_weight`.
*   **Dependencies:**
    *   A task that blocks other tasks (i.e., its ID is present in the `dependencies` list of other tasks) receives a `dependency_weight` bonus for each task it blocks. This ensures that foundational tasks are prioritized.

The algorithm is designed to be **configurable** through a `config` dictionary, allowing easy adjustment of weights and thresholds for different prioritization preferences.

## Design Decisions

*   **Django REST Framework for API:** Chosen for its efficiency in building RESTful APIs, providing serializers for data validation and clear view structures.
*   **Vanilla JavaScript Frontend:** Adhering to the assignment's requirement, ensuring a lightweight and focused implementation without external frameworks.
*   **Scoring Algorithm Modularity:** The `calculate_task_score` function is separated into `scoring.py` to promote reusability and testability, making the "brain" of the application independent of Django's ORM or views.
*   **Data Persistence:** Tasks submitted via the frontend are now saved to the SQLite database, fulfilling the implicit requirement for a persistent task management system.
*   **Dedicated Delete Endpoint:** A specific `DELETE` API endpoint (`/api/tasks/<id>/`) was implemented for clear and RESTful task removal.
*   **Frontend-Backend Communication:** Frontend uses absolute URLs for API calls (`http://127.0.0.1:8000/api/tasks/`) to ensure proper communication when `index.html` is served from the local file system (CORS handled by `django-cors-headers`).
*   **Input Handling:** The frontend allows both individual task input and bulk JSON pasting, offering flexibility to the user.
*   **Error Handling (Frontend & Backend):** Basic validation is implemented on the frontend to provide immediate user feedback. The backend uses Django REST Framework's serializer validation and custom error handling for robustness.
*   **Simplified Dependency Handling:** For the core assignment, circular dependency detection is a placeholder. A full implementation would involve graph traversal algorithms (e.g., DFS) to detect cycles. This was a trade-off to focus on the core scoring logic within the given time.
*   **Temporary Task IDs in Frontend:** When tasks are added individually on the frontend without a predefined ID, temporary IDs are assigned to facilitate dependency tracking within the client-side `tasksData` array before sending to the backend.

## Time Breakdown (Approximate)

*   **Phase 1: Project Setup:** 15 mins
*   **Phase 2: Backend Development:** 2 hours (Model, Serializer, Algorithm, API Endpoints, URLs, Data Persistence, Delete Endpoint)
*   **Phase 3: Frontend Development:** 2 hours (HTML Structure, CSS Styling, JavaScript Logic, Suggested Tasks Button, Delete Button)
*   **Phase 4: Quality Check & Documentation:** 1 hour (Unit Tests, README.md)

## Bonus Challenges (Not implemented in this version to focus on core requirements and time constraints)

*   **Dependency Graph Visualization:** Could be implemented using a JavaScript library like D3.js or Mermaid.js to visualize task dependencies and highlight circular ones.
*   **Date Intelligence:** Incorporating a library to handle weekends/holidays for more accurate urgency calculation.
*   **Eisenhower Matrix View:** A 2D grid visualization could be added to the frontend to categorize tasks by Urgency vs. Importance.
*   **Learning System:** A feedback mechanism could allow users to rate suggestions, and the algorithm could dynamically adjust weights over time (e.g., using a simple reinforcement learning approach).

## Future Improvements

*   **Robust Circular Dependency Detection:** Implement a proper graph-based algorithm (e.g., Tarjan's or Kosaraju's algorithm) on the backend to accurately detect and report circular dependencies, potentially preventing them from being created or assigning a penalty to tasks involved.
*   **User Authentication:** Add user accounts to manage personal task lists.
*   **Advanced Filtering/Searching:** Allow users to filter tasks by due date range, importance, or keywords.
*   **Real-time Updates:** Use WebSockets for real-time task updates and priority changes without requiring manual page refreshes.
*   **Better UI/UX:** Enhance the frontend with a more modern design, better accessibility, and potentially a more interactive task editing experience.
*   **Comprehensive Backend Validation:** Add more stringent validation to the `TaskSerializer` beyond basic field types (e.g., custom validators for due date logic or dependency cycles).
*   **Optimized Dependency Scoring:** For large numbers of tasks, the current dependency scoring could be optimized for performance.
*   **Full CRUD API for Tasks:** While DELETE is implemented, full Create, Retrieve (individual), Update, Delete operations on individual tasks via API could be beneficial.
