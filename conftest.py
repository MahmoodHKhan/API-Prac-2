from urllib import response

import pytest
import requests
import os

# Load environment variables from .env file
# Add command line options to switch between different environments (e.g., staging, production)
def pytest_addoption(parser):
    parser.addoption("--env", 
                     action="store", 
                     default="dev", 
                     help="Environment to run tests against (staging or production)"
                     )
@pytest.fixture(scope="session")
def env_config(request):
    """Loads environment-specific URLs from environment variables."""
    env = request.config.getoption("--env")
    envs = {
        "dev": "https://jsonplaceholder.typicode.com",
        "staging": "https://staging-api.example.com",
        "production": "https://api.example.com"
    }
    return envs.get(env, envs["dev"])

@pytest.fixture(scope="session")
def api_session():
    """Efficiency Hack: Use a session object.
    This reuses the underlying TCP connection, making tests 2-3x faster."""
    session = requests.Session()
    #You can set default headers for the entire session here 
    session.headers.update({
        "Content-type": "application/json",
        "Accept": "application/json"
    })

    yield session
    #Teardown: Close the session after all tests are done
    session.close()

@pytest.fixture(scope="function")
def authenticated_session(api_session):
        """Authentication Fixture: Automatically log in and store the token."""
         # Simulate login and token retrieval
        token = os.getenv("API_TOKEN", "default_mock_token")
        api_session.headers.update({"Authorization": f"Bearer {token}"})
        return api_session

@pytest.fixture
def temporary_post(authenticated_session, env_config):
    # Setup: Create the post
        payload = {"title": "Temp", "body": "Delete me", "userId": 1}
        response = authenticated_session.post(f"{env_config}/posts", json=payload)
        post_id = response.json()["id"]
    
        yield post_id  # This passes the ID to the test
    
        # Teardown: Delete the post automatically after the test finishes
        authenticated_session.delete(f"{env_config}/posts/{post_id}")
        print(f"\nCleaned up post {post_id}")

def test_update_existing_post(authenticated_session, env_config, temporary_post):
        # This test uses the 'temporary_post' fixture
        response = authenticated_session.put(
        f"{env_config}/posts/{temporary_post}", 
        json={"title": "Updated Title"}
        )
        assert response.status_code == 200

    
    
@pytest.fixture(scope="session")
def env_config():
        return "https://jsonplaceholder.typicode.com"
        response = api_session.post("https://jsonplaceholder.typicode.com/login", json={
            "username": "testuser",
            "password": "testpass"
        })
        token = response.json().get("token")
        api_session.headers.update({"Authorization": f"Bearer {token}"})
        return api_session