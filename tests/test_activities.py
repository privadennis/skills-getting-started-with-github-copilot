import pytest


class TestGetActivities:
    def test_get_activities_returns_all_activities(self, client):
        # Arrange: client fixture

        # Act
        response = client.get("/activities")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 3
        assert "Chess Club" in data
        assert "Programming Class" in data
        assert "Gym Class" in data

    def test_activity_has_required_fields(self, client):
        # Arrange: client fixture

        # Act
        response = client.get("/activities")
        data = response.json()

        # Assert
        for activity_name, activity_data in data.items():
            assert "description" in activity_data
            assert "schedule" in activity_data
            assert "max_participants" in activity_data
            assert "participants" in activity_data
            assert isinstance(activity_data["participants"], list)


class TestSignupForActivity:
    def test_signup_success(self, client):
        # Arrange
        activity = "Chess Club"
        email = "newstudent@mergington.edu"

        # Act
        response = client.post(f"/activities/{activity}/signup?email={email}")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert email in data["message"]

        # Verify participant was added
        activities_response = client.get("/activities")
        assert email in activities_response.json()[activity]["participants"]

    def test_signup_already_registered(self, client):
        # Arrange
        activity = "Chess Club"
        email = "michael@mergington.edu"

        # Act
        response = client.post(f"/activities/{activity}/signup?email={email}")

        # Assert
        assert response.status_code == 400
        data = response.json()
        assert "already signed up" in data["detail"]

    def test_signup_activity_not_found(self, client):
        # Arrange
        activity = "NonExistent Activity"
        email = "student@mergington.edu"

        # Act
        response = client.post(f"/activities/{activity}/signup?email={email}")

        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"]


class TestRemoveParticipant:
    def test_remove_participant_success(self, client):
        # Arrange
        activity = "Chess Club"
        email = "michael@mergington.edu"

        # Act
        response = client.delete(f"/activities/{activity}/participants?email={email}")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "Removed" in data["message"]

        # Verify participant was removed
        activities_response = client.get("/activities")
        assert email not in activities_response.json()[activity]["participants"]

    def test_remove_participant_not_found(self, client):
        # Arrange
        activity = "Chess Club"
        email = "nonexistent@mergington.edu"

        # Act
        response = client.delete(f"/activities/{activity}/participants?email={email}")

        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"]

    def test_remove_participant_activity_not_found(self, client):
        # Arrange
        activity = "NonExistent Activity"
        email = "student@mergington.edu"

        # Act
        response = client.delete(f"/activities/{activity}/participants?email={email}")

        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"]


class TestRootRedirect:
    def test_root_redirects_to_static(self, client):
        # Arrange: client fixture

        # Act
        response = client.get("/", follow_redirects=False)

        # Assert
        assert response.status_code in (301, 302, 307, 308)
        assert "/static/index.html" in response.headers["location"]
