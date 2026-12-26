from datetime import timedelta

from models import Category, Task, User
from models.task import HIGH_PRIORITY_MAX, PRIORITY_NAMES, STATUS_DONE, VALID_STATUSES
from utils.helpers import percentage, utcnow

RECENT_ACTIVITY_DAYS = 7


def _tasks_by_status():
    counts = Task.count_by(Task.status)
    return {status: counts.get(status, 0) for status in VALID_STATUSES}


def task_stats():
    by_status = _tasks_by_status()
    total = Task.count_where()
    return {
        'total': total,
        **by_status,
        'overdue': len(Task.list_overdue()),
        'completion_rate': percentage(by_status[STATUS_DONE], total),
    }


def summary():
    now = utcnow()
    recent = now - timedelta(days=RECENT_ACTIVITY_DAYS)
    by_priority = Task.count_by(Task.priority)
    overdue_tasks = Task.list_overdue()
    users = User.list_with_task_counts()
    return {
        'generated_at': str(now),
        'overview': {
            'total_tasks': Task.count_where(),
            'total_users': len(users),
            'total_categories': Category.count(),
        },
        'tasks_by_status': _tasks_by_status(),
        'tasks_by_priority': {name: by_priority.get(level, 0) for level, name in PRIORITY_NAMES.items()},
        'overdue': {
            'count': len(overdue_tasks),
            'tasks': [
                {
                    'id': task.id,
                    'title': task.title,
                    'due_date': str(task.due_date),
                    'days_overdue': (now - task.due_date).days,
                }
                for task in overdue_tasks
            ],
        },
        'recent_activity': {
            'tasks_created_last_7_days': Task.count_where(Task.created_at >= recent),
            'tasks_completed_last_7_days': Task.count_where(Task.status == STATUS_DONE, Task.updated_at >= recent),
        },
        'user_productivity': [
            {
                'user_id': user.id,
                'user_name': user.name,
                'total_tasks': total,
                'completed_tasks': completed,
                'completion_rate': percentage(completed, total),
            }
            for user, total, completed in users
        ],
    }


def user_statistics(user_id):
    tasks = Task.list_by_user(user_id)
    by_status = {status: sum(task.status == status for task in tasks) for status in VALID_STATUSES}
    return {
        'total_tasks': len(tasks),
        **by_status,
        'overdue': sum(task.is_overdue() for task in tasks),
        'high_priority': sum(task.priority <= HIGH_PRIORITY_MAX for task in tasks),
        'completion_rate': percentage(by_status[STATUS_DONE], len(tasks)),
    }
