from django.test import TestCase
from datetime import date, timedelta
from tasks.scoring import calculate_task_score, sort_tasks

# Create your tests here.

class ScoringAlgorithmTests(TestCase):

    def test_urgency_past_due(self):
        task = {"title": "Past Due Task", "due_date": "2025-11-20", "importance": 5, "estimated_hours": 3, "dependencies": []}
        # Assuming today is 2025-11-30, 10 days past due
        result = calculate_task_score(task)
        # Score should be significantly higher due to past due date
        self.assertTrue(result['score'] > 100) # Expect a high score
        self.assertIn("Past due by", result['explanation'][0])

    def test_urgency_near_due(self):
        today = date.today()
        due_date = today + timedelta(days=2) # Due in 2 days
        task = {"title": "Near Due Task", "due_date": due_date.isoformat(), "importance": 5, "estimated_hours": 3, "dependencies": []}
        result = calculate_task_score(task)
        # Score should be elevated for tasks due soon
        self.assertTrue(result['score'] > 50)
        self.assertIn("Due in 2 days", result['explanation'][0])

    def test_urgency_future_date(self):
        today = date.today()
        due_date = today + timedelta(days=30) # Due in 30 days
        task = {"title": "Future Task", "due_date": due_date.isoformat(), "importance": 5, "estimated_hours": 3, "dependencies": []}
        result = calculate_task_score(task)
        # Score should be lower for tasks far in the future
        self.assertTrue(result['score'] < 50)
        self.assertIn("Due in 30 days", result['explanation'][0])

    def test_importance_weighting(self):
        task_high_importance = {"title": "High Importance", "due_date": "2026-01-01", "importance": 10, "estimated_hours": 3, "dependencies": []}
        task_low_importance = {"title": "Low Importance", "due_date": "2026-01-01", "importance": 1, "estimated_hours": 3, "dependencies": []}
        result_high = calculate_task_score(task_high_importance)
        result_low = calculate_task_score(task_low_importance)
        self.assertTrue(result_high['score'] > result_low['score'])
        self.assertIn("Importance rating: 10", result_high['explanation'][1])

    def test_effort_quick_win(self):
        task_quick_win = {"title": "Quick Win", "due_date": "2026-01-01", "importance": 5, "estimated_hours": 1, "dependencies": []}
        task_long_effort = {"title": "Long Effort", "due_date": "2026-01-01", "importance": 5, "estimated_hours": 5, "dependencies": []}
        result_quick = calculate_task_score(task_quick_win)
        result_long = calculate_task_score(task_long_effort)
        self.assertTrue(result_quick['score'] > result_long['score'])
        self.assertIn("Quick win!", result_quick['explanation'][2])

    def test_invalid_due_date(self):
        task = {"title": "Invalid Date Task", "due_date": "not-a-date", "importance": 5, "estimated_hours": 1, "dependencies": []}
        result = calculate_task_score(task)
        self.assertIn("Invalid due date format. Urgency not calculated.", result['explanation'])

    def test_missing_data(self):
        task = {"title": "Missing Data Task"}
        result = calculate_task_score(task) # Should use default values
        self.assertIsNotNone(result['score'])
        self.assertIn("No valid due date provided. Urgency not calculated.", result['explanation'])

    def test_dependency_blocking(self):
        task_A = {"id": 1, "title": "Task A", "due_date": "2026-01-01", "importance": 5, "estimated_hours": 3, "dependencies": []}
        task_B = {"id": 2, "title": "Task B (blocks A)", "due_date": "2026-01-01", "importance": 5, "estimated_hours": 3, "dependencies": [1]}
        all_tasks = [task_A, task_B]
        
        result_A = calculate_task_score(task_A, all_tasks=all_tasks) # Task A is blocked by B
        result_B = calculate_task_score(task_B, all_tasks=all_tasks) # Task B blocks A

        # B should have a higher score due to blocking A
        self.assertTrue(result_A['score'] < result_B['score'])
        self.assertIn("Blocks other tasks", result_B['explanation'])

    def test_sorting_strategies(self):
        today = date.today()
        task1 = {"id": 1, "title": "Task 1 (High Importance)", "due_date": (today + timedelta(days=10)).isoformat(), "importance": 10, "estimated_hours": 5, "dependencies": []}
        task2 = {"id": 2, "title": "Task 2 (Quick Win)", "due_date": (today + timedelta(days=50)).isoformat(), "importance": 3, "estimated_hours": 1, "dependencies": []}
        task3 = {"id": 3, "title": "Task 3 (Urgent)", "due_date": (today - timedelta(days=5)).isoformat(), "importance": 7, "estimated_hours": 8, "dependencies": []}
        
        all_tasks = [task1, task2, task3]

        # Smart Balance (default)
        sorted_smart = sort_tasks(all_tasks, strategy="Smart Balance")
        # Task 3 (Urgent) should be first, then Task 1 (High Importance), then Task 2 (Quick Win)
        self.assertEqual(sorted_smart[0]['id'], 3)
        self.assertEqual(sorted_smart[1]['id'], 1)
        self.assertEqual(sorted_smart[2]['id'], 2)

        # Fastest Wins
        sorted_fast = sort_tasks(all_tasks, strategy="Fastest Wins")
        # Task 2 (Quick Win) should be first
        self.assertEqual(sorted_fast[0]['id'], 2)

        # High Impact
        sorted_high_impact = sort_tasks(all_tasks, strategy="High Impact")
        # Task 1 (High Importance) should be first
        self.assertEqual(sorted_high_impact[0]['id'], 1)

        # Deadline Driven
        sorted_deadline = sort_tasks(all_tasks, strategy="Deadline Driven")
        # Task 3 (Urgent/Past Due) should be first
        self.assertEqual(sorted_deadline[0]['id'], 3)
