import unittest

from models import Project, Task, User


class ModelTests(unittest.TestCase):
    def setUp(self) -> None:
        User._id_counter = 1
        Project._id_counter = 1
        Task._id_counter = 1

    def test_user_creation_and_email_normalization(self) -> None:
        user = User(name="Taylor", email="TAYLOR@Example.com")
        self.assertEqual(user.id, 1)
        self.assertEqual(user.email, "taylor@example.com")
        self.assertEqual(user.project_ids, [])

    def test_project_due_date_validation(self) -> None:
        with self.assertRaises(ValueError):
            Project(title="App", description="desc", due_date="10/10/2026", user_id=1)

    def test_task_status_validation_and_complete(self) -> None:
        task = Task(title="Draft", project_id=1)
        self.assertEqual(task.status, "todo")
        task.complete()
        self.assertEqual(task.status, "done")
        with self.assertRaises(ValueError):
            task.status = "closed"

    def test_relationship_helpers(self) -> None:
        user = User(name="Sam", email="sam@example.com")
        project = Project(title="Site", description="Build it", due_date="2026-05-01", user_id=user.id)
        task = Task(title="Mockups", project_id=project.id, assigned_to=user.id)
        user.add_project(project.id)
        project.add_task(task.id)
        self.assertIn(project.id, user.project_ids)
        self.assertIn(task.id, project.task_ids)

    def test_collection_from_list(self) -> None:
        raw_users = [{"id": 5, "name": "Jane", "email": "jane@example.com", "project_ids": []}]
        users = User.collection_from_list(raw_users)
        self.assertEqual(len(users), 1)
        self.assertEqual(users[0].id, 5)


if __name__ == "__main__":
    unittest.main()
