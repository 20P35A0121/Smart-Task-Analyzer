from datetime import date, timedelta

def calculate_task_score(task, all_tasks=None, config=None):
    """
    Calculates a priority score for a single task.
    Higher score = Higher priority.
    """
    score = 0
    explanation = []

    if not config:
        config = {
            'urgency_weight': 2.0,
            'importance_weight': 5.0,
            'effort_weight': 1.0,
            'dependency_weight': 15.0,
            'past_due_multiplier': 5.0, # Increased from 2.0
            'near_due_threshold_days': 3,
            'quick_win_effort_hours': 2,
            'quick_win_bonus': 10,
        }

    # 1. Input Validation and Default Values
    title = task.get('title', 'Untitled Task')
    due_date_str = task.get('due_date')
    # Ensure importance is an integer, default to 5
    importance = int(task.get('importance', 5) or 5)
    # Ensure estimated_hours is a float, default to 1
    estimated_hours = float(task.get('estimated_hours', 1) or 1)
    dependencies = task.get('dependencies', [])

    # Ensure importance is within 1-10 range
    importance = max(1, min(10, importance))

    # Ensure estimated_hours is positive
    estimated_hours = max(0.5, estimated_hours)

    due_date = None
    if due_date_str:
        if isinstance(due_date_str, date): # If it's already a date object
            due_date = due_date_str
        else:
            try:
                due_date = date.fromisoformat(due_date_str)
            except ValueError:
                explanation.append("Invalid due date format. Urgency not calculated.")

    # 2. Urgency Calculation
    if due_date:
        today = date.today()
        days_until_due = (due_date - today).days

        if days_until_due < 0: # Past due
            urgency_score = abs(days_until_due) * config['past_due_multiplier'] * config['urgency_weight']
            score += urgency_score
            explanation.append(f"Past due by {abs(days_until_due)} days (Score: +{urgency_score:.1f}).")
        elif days_until_due <= config['near_due_threshold_days']: # Due very soon
            urgency_score = (config['near_due_threshold_days'] - days_until_due + 1) * config['urgency_weight']
            score += urgency_score
            explanation.append(f"Due in {days_until_due} days (Score: +{urgency_score:.1f}).")
        else:
            # Tasks far in the future get a negative score based on how far, to de-prioritize them
            # This creates a natural prioritization for closer tasks without making far tasks irrelevant
            urgency_score = -days_until_due * 0.5 # A small negative weight for future tasks
            score += urgency_score
            explanation.append(f"Due in {days_until_due} days (Score: {urgency_score:.1f}).")
    else:
        explanation.append("No valid due date provided. Urgency not calculated.")

    # 3. Importance Weighting
    importance_score = importance * config['importance_weight']
    score += importance_score
    explanation.append(f"Importance rating: {importance} (Score: +{importance_score:.1f}).")

    # 4. Effort (Quick wins logic) - Lower effort gets a bonus, higher effort gets a penalty
    effort_score = 0
    if estimated_hours <= config['quick_win_effort_hours']:
        effort_score = config['quick_win_bonus']
        score += effort_score
        explanation.append(f"Quick win! Estimated {estimated_hours} hours (Score: +{effort_score:.1f}).")
    else:
        # Penalize higher effort tasks slightly to balance with quick wins
        effort_score = -(estimated_hours - config['quick_win_effort_hours']) * config['effort_weight']
        score += effort_score
        explanation.append(f"Estimated {estimated_hours} hours (Score: {effort_score:.1f}).")

    # 5. Dependencies
    # This part requires knowledge of all_tasks to determine if current task is blocking others
    dependency_blocking_score = 0
    if all_tasks and 'id' in task:
        for other_task in all_tasks:
            other_dependencies = other_task.get('dependencies', [])
            if task['id'] in other_dependencies:
                # This task blocks another task, give it a score boost
                dependency_blocking_score += config['dependency_weight']
        if dependency_blocking_score > 0:
            score += dependency_blocking_score
            explanation.append(f"Blocks other tasks (Score: +{dependency_blocking_score:.1f}).")

    # Basic Circular Dependency Detection (simplified for a single task calculation)
    # A full circular dependency detection requires a graph traversal across all tasks.
    # For now, we'll just add a flag, this will be improved in a dedicated function.
    is_circular = False # Placeholder, needs global check
    if is_circular:
        explanation.append("Warning: Task is part of a circular dependency (score not adjusted).")

    return {
        'title': title,
        'score': round(score, 2),
        'explanation': explanation,
        'importance': importance, # Explicitly include defaulted importance
        'estimated_hours': estimated_hours, # Explicitly include defaulted estimated_hours
        **task
    }

def detect_circular_dependencies(tasks):
    # This is a placeholder for a more robust graph-based detection
    # For the initial implementation, we'll simply return an empty list
    # This will be expanded later.
    return []

def sort_tasks(tasks, strategy="Smart Balance", config=None):
    # Apply the scoring algorithm to all tasks
    scored_tasks = []
    task_map = {t.get('id'): t for t in tasks if 'id' in t} # For dependency lookup

    for task in tasks:
        # Pass all_tasks for dependency resolution
        scored_tasks.append(calculate_task_score(task, all_tasks=tasks, config=config))

    # Sort based on the chosen strategy
    if strategy == "Fastest Wins":
        # Prioritize low-effort tasks, then by score
        sorted_tasks = sorted(scored_tasks, key=lambda x: (x.get('estimated_hours', 1000), -x.get('score', 0)))
        return sorted_tasks
    elif strategy == "High Impact":
        # Prioritize importance, then by score
        sorted_tasks = sorted(scored_tasks, key=lambda x: (-x.get('importance', 0), -x.get('score', 0)))
        return sorted_tasks
    elif strategy == "Deadline Driven":
        # Prioritize by due date (earliest first), then by score
        def get_due_date_key(task):
            due_date_str = task.get('due_date')
            if due_date_str:
                try:
                    return date.fromisoformat(due_date_str)
                except ValueError:
                    pass
            return date.max # Put tasks without valid due dates last

        sorted_tasks = sorted(scored_tasks, key=lambda x: (get_due_date_key(x), -x.get('score', 0)))
        return sorted_tasks
    elif strategy == "Smart Balance":
        # Default to the calculated score
        sorted_tasks = sorted(scored_tasks, key=lambda x: -x.get('score', 0))
        return sorted_tasks
    else:
        # Default to Smart Balance if an unknown strategy is provided
        sorted_tasks = sorted(scored_tasks, key=lambda x: -x.get('score', 0))
        return sorted_tasks
