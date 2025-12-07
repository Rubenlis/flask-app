import pytest
from app import create_app, db
from models import User, Task

class TestIntegration:

    @pytest.fixture
    def client(self):
        app = create_app()
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

        with app.test_client() as client:
            with app.app_context():
                db.create_all()
                yield client
                db.session.remove()
                db.drop_all()

    def test_register_login_flow(self, client):
        """Test register + login flow through the API"""
        # 1. Register
        response = client.post('/register', data={
            'username': 'testuser',
            'password': 'testpass',
            'confirm': 'testpass'
        }, follow_redirects=True)

        assert response.status_code == 200
        assert b'Registration successful' in response.data

        # 2. Login
        response = client.post('/login', data={
            'username': 'testuser',
            'password': 'testpass'
        }, follow_redirects=True)

        assert response.status_code == 200
        assert b'Logged in successfully' in response.data

    def test_create_task_via_post(self, client):
        """Test creating a task via POST"""
        # First create a user and login
        user = User(username='testuser')
        user.set_password('testpass')
        db.session.add(user)
        db.session.commit()

        # Simulate login (set session)
        with client.session_transaction() as session:
            session['user_id'] = user.id

        # Create task
        response = client.post('/tasks/new', data={
            'title': 'Test Task',
            'description': 'Test Description',
            'due_date': '2024-12-31'
        }, follow_redirects=True)

        assert response.status_code == 200
        assert b'Task created' in response.data

        # Verify task was created
        task = Task.query.first()
        assert task is not None
        assert task.title == 'Test Task'

    def test_toggle_task(self, client):
        """Test editing or toggling a task"""
        # Create user and task
        user = User(username='testuser')
        user.set_password('testpass')
        db.session.add(user)
        db.session.commit()

        task = Task(title='Test Task', user_id=user.id)
        db.session.add(task)
        db.session.commit()

        # Simulate login
        with client.session_transaction() as session:
            session['user_id'] = user.id

        # Toggle task
        response = client.post(f'/tasks/{task.id}/toggle',
                             follow_redirects=True)

        assert response.status_code == 200
        assert b'Task status updated' in response.data

        # Verify task was toggled
        task = Task.query.first()
        assert task.is_completed == True

if __name__ == '__main__':
    pytest.main([__file__, '-v'])