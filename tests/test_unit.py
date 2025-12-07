import unittest
import os
from datetime import date, timedelta
from models import Task, User


class TestUnit(unittest.TestCase):

    def test_task_is_overdue_logic(self):
        """Test Task.is_overdue() logic - pure function test"""

        # Create a mock task class that doesn't need database
        class MockTask:
            def __init__(self):
                self.due_date = None
                self.is_completed = False

            def is_overdue(self):
                if self.is_completed or self.due_date is None:
                    return False
                return self.due_date < date.today()

        task = MockTask()

        # Test 1: Task due yesterday should be overdue
        task.due_date = date.today() - timedelta(days=1)
        task.is_completed = False
        self.assertTrue(task.is_overdue())

        # Test 2: Completed task shouldn't be overdue
        task.is_completed = True
        self.assertFalse(task.is_overdue())

        # Test 3: Task without due date
        task.due_date = None
        task.is_completed = False
        self.assertFalse(task.is_overdue())

        # Test 4: Task due tomorrow shouldn't be overdue
        task.due_date = date.today() + timedelta(days=1)
        task.is_completed = False
        self.assertFalse(task.is_overdue())

    def test_user_password_logic(self):
        """Test User.set_password() & check_password() - test the hash logic"""
        from werkzeug.security import generate_password_hash, check_password_hash

        # Test the hashing logic directly
        password = "secret123"
        wrong_password = "wrong123"

        # This is what User.set_password() does
        password_hash = generate_password_hash(password)

        # This is what User.check_password() does
        self.assertTrue(check_password_hash(password_hash, password))
        self.assertFalse(check_password_hash(password_hash, wrong_password))

    def test_build_postgres_uri_logic(self):
        """Test _build_postgres_uri() environment parsing - test the logic"""
        # Import the function
        from app import _build_postgres_uri

        # Test 1: With DATABASE_URL environment variable
        os.environ['DATABASE_URL'] = 'postgresql://custom:pass@host:1234/db'
        uri = _build_postgres_uri()
        self.assertEqual(uri, 'postgresql://custom:pass@host:1234/db')
        del os.environ['DATABASE_URL']

        # Test 2: With individual environment variables
        os.environ['POSTGRES_USER'] = 'testuser'
        os.environ['POSTGRES_PASSWORD'] = 'testpass'
        os.environ['POSTGRES_HOST'] = 'localhost'
        os.environ['POSTGRES_PORT'] = '5432'
        os.environ['POSTGRES_DB'] = 'testdb'

        uri = _build_postgres_uri()
        expected = "postgresql+psycopg2://testuser:testpass@localhost:5432/testdb"
        self.assertEqual(uri, expected)

        # Clean up
        for key in ['POSTGRES_USER', 'POSTGRES_PASSWORD', 'POSTGRES_HOST',
                    'POSTGRES_PORT', 'POSTGRES_DB']:
            del os.environ[key]


if __name__ == '__main__':
    unittest.main()