let tasksData = []; // This will hold all tasks added, either individually or via bulk JSON

document.addEventListener('DOMContentLoaded', () => {
    const addIndividualTaskButton = document.getElementById('addIndividualTask');
    const analyzeTasksButton = document.getElementById('analyzeTasksButton');
    const sortingStrategySelect = document.getElementById('sortingStrategy');
    const jsonTaskInput = document.getElementById('jsonTaskInput');
    const showSuggestedTasksButton = document.getElementById('showSuggestedTasksButton');

    addIndividualTaskButton.addEventListener('click', addIndividualTask);
    analyzeTasksButton.addEventListener('click', analyzeTasks);
    sortingStrategySelect.addEventListener('change', analyzeTasks); // Re-analyze when strategy changes
    showSuggestedTasksButton.addEventListener('click', showSuggestedTasks); // Event listener for new button
});

function getTaskInput() {
    // Check if JSON input is provided
    const jsonInput = document.getElementById('jsonTaskInput').value.trim();
    if (jsonInput) {
        try {
            const parsedTasks = JSON.parse(jsonInput);
            if (Array.isArray(parsedTasks)) {
                // Assign temporary IDs if not present for dependency tracking
                return parsedTasks.map((task, index) => ({ id: task.id || `temp-${index}`, ...task }));
            } else {
                alert('JSON input must be a valid array of tasks.');
                return [];
            }
        } catch (error) {
            alert('Invalid JSON format. Please correct it.');
            console.error('JSON parsing error:', error);
            return [];
        }
    }

    // If no JSON, collect individual task
    const title = document.getElementById('taskTitle').value;
    const due_date = document.getElementById('taskDueDate').value;
    const estimated_hours = parseFloat(document.getElementById('taskEstimatedHours').value);
    const importance = parseInt(document.getElementById('taskImportance').value);
    const dependenciesInput = document.getElementById('taskDependencies').value;
    const dependencies = dependenciesInput ? dependenciesInput.split(',').map(s => s.trim()).filter(s => s) : [];

    if (!title || !due_date || isNaN(estimated_hours) || isNaN(importance)) {
        alert('Please fill in all individual task fields correctly.');
        return [];
    }

    // Assign a temporary ID to the individual task
    const newTaskId = `temp-${Date.now()}`;

    return [{
        id: newTaskId,
        title,
        due_date,
        estimated_hours,
        importance,
        dependencies
    }];
}


async function addIndividualTask() {
    const individualTask = getTaskInput();
    if (individualTask.length > 0) {
        // Instead of just adding to tasksData, send this individual task to the backend
        // The backend's analyze endpoint can handle a list of tasks, even a single-element list.
        const taskListDiv = document.getElementById('taskList');
        taskListDiv.innerHTML = '<p>Adding task...</p>'; // Loading state

        try {
            const response = await fetch('http://127.0.0.1:8000/api/tasks/analyze/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ tasks: individualTask, strategy: 'Smart Balance' }) // Send single task in 'tasks' array
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Failed to add task. Check input and server logs.');
            }

            alert('Task added successfully!');
            clearIndividualTaskFields(); // Clear the form after adding
            showSuggestedTasks(); // Refresh the displayed tasks (e.g., show updated suggestions)
        } catch (error) {
            console.error('Error adding individual task:', error);
            taskListDiv.innerHTML = `<p style="color: red;">Error: ${error.message || 'Failed to add task.'}</p>`;
        }
    }
}

function clearIndividualTaskFields() {
    document.getElementById('taskTitle').value = '';
    document.getElementById('taskDueDate').value = '';
    document.getElementById('taskEstimatedHours').value = '1';
    document.getElementById('taskImportance').value = '5';
    document.getElementById('taskDependencies').value = '';
}


async function analyzeTasks() {
    console.log("analyzeTasks function called.");
    let tasksToAnalyze = [];

    // Prioritize JSON input if available
    const jsonInput = document.getElementById('jsonTaskInput').value.trim();
    if (jsonInput) {
        try {
            const parsedTasks = JSON.parse(jsonInput);
            if (Array.isArray(parsedTasks)) {
                tasksToAnalyze = parsedTasks.map((task, index) => ({ id: task.id || `temp-${index}`, ...task }));
            } else {
                alert('JSON input must be a valid array of tasks.');
                return;
            }
        } catch (error) {
            alert('Invalid JSON format. Please correct it.');
            console.error('JSON parsing error:', error);
            return;
        }
    } else {
        // If no JSON, use tasks accumulated from individual input
        tasksToAnalyze = tasksData.map((task, index) => ({ id: task.id || `temp-${index}`, ...task }));
    }

    if (tasksToAnalyze.length === 0) {
        const taskListDiv = document.getElementById('taskList');
        taskListDiv.innerHTML = '<p>No tasks provided for analysis. Please add tasks using the form or JSON input.</p>';
        return;
    }

    const strategy = document.getElementById('sortingStrategy').value;
    const taskListDiv = document.getElementById('taskList');
    taskListDiv.innerHTML = '<p>Analyzing tasks...</p>'; // Loading state

    console.log("Tasks to send:", tasksToAnalyze);
    console.log("Strategy to send:", strategy);

    try {
        const response = await fetch('http://127.0.0.1:8000/api/tasks/analyze/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ tasks: tasksToAnalyze, strategy: strategy })
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to analyze tasks. Check input and server logs.');
        }

        const sortedTasks = await response.json();
        displayResults(sortedTasks);
    } catch (error) {
        console.error('Error:', error);
        taskListDiv.innerHTML = `<p style="color: red;">Error: ${error.message || 'Failed to analyze tasks.'}</p>`;
    }
}

function displayResults(tasks) {
    const taskListDiv = document.getElementById('taskList');
    taskListDiv.innerHTML = ''; // Clear previous results

    if (tasks.length === 0) {
        taskListDiv.innerHTML = '<p>No tasks to display.</p>';
        return;
    }

    tasks.forEach(task => {
        const taskCard = document.createElement('div');
        taskCard.classList.add('task-card');

        let priorityClass = 'priority-low';
        if (task.score >= 100) { // Example thresholds, adjust as needed
            priorityClass = 'priority-high';
        } else if (task.score >= 50) {
            priorityClass = 'priority-medium';
        }
        taskCard.classList.add(priorityClass);

        const explanationsHtml = task.explanation ? task.explanation.map(exp => `<li>${exp}</li>`).join('') : '';

        taskCard.innerHTML = `
            <h3>${task.title} <span class="score">Score: ${task.score}</span></h3>
            <p><strong>Due:</strong> ${task.due_date}</p>
            <p><strong>Effort:</strong> ${task.estimated_hours} hours</p>
            <p><strong>Importance:</strong> ${task.importance}</p>
            <p><strong>Dependencies:</strong> ${task.dependencies && task.dependencies.length > 0 ? task.dependencies.join(', ') : 'None'}</p>
            <h4>Explanation:</h4>
            <ul>${explanationsHtml}</ul>
            <button class="delete-task-button" data-task-id="${task.id}">Finished (Delete)</button>
        `;
        taskListDiv.appendChild(taskCard);
    });
    // Attach event listeners to the new delete buttons
    document.querySelectorAll('.delete-task-button').forEach(button => {
        button.addEventListener('click', handleDeleteTask);
    });
}

async function handleDeleteTask(event) {
    const taskId = event.target.dataset.taskId;
    if (!confirm(`Are you sure you want to mark task "${taskId}" as finished and delete it?`)) {
        return;
    }

    try {
        const response = await fetch(`http://127.0.0.1:8000/api/tasks/${taskId}/`, {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json',
            },
        });

        if (response.status === 204) {
            alert('Task deleted successfully!');
            // Refresh tasks after deletion
            // If coming from analyze, re-analyze. If from suggest, re-suggest.
            // For simplicity, let's re-fetch suggested tasks to update the list.
            showSuggestedTasks(); 
        } else if (!response.ok) {
            const errorText = await response.text(); // Get raw text for non-JSON errors
            throw new Error(`Failed to delete task: ${response.status} ${errorText}`);
        }
    } catch (error) {
        console.error('Error deleting task:', error);
        alert(`Error deleting task: ${error.message}`);
    }
}


async function showSuggestedTasks() {
    console.log("showSuggestedTasks function called.");
    const taskListDiv = document.getElementById('taskList');
    taskListDiv.innerHTML = '<p>Fetching suggested tasks...</p>'; // Loading state

    try {
        const response = await fetch('http://127.0.0.1:8000/api/tasks/suggest/', {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
            },
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to fetch suggested tasks. Check server logs.');
        }

        const suggestedTasks = await response.json();
        displayResults(suggestedTasks);
    } catch (error) {
        console.error('Error fetching suggested tasks:', error);
        taskListDiv.innerHTML = `<p style="color: red;">Error: ${error.message || 'Failed to fetch suggested tasks.'}</p>`;
    }
}
