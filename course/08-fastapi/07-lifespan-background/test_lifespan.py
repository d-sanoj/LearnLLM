from fastapi.testclient import TestClient

from app.lifespan import AUDIT_LOG, EVENTS, KeywordModel, app


def test_model_loaded_once_and_cleaned_up():
    EVENTS.clear()
    KeywordModel.loads = 0
    with TestClient(app) as client:
        for _ in range(3):
            assert client.post("/classify", params={"text": "reset password"}).json() == {
                "label": "access"
            }
        model = app.state.model
        assert KeywordModel.loads == 1 and not model.closed
    assert EVENTS == ["startup", "shutdown"]
    assert model.closed and app.state.http.is_closed


def test_background_task_runs_after_response():
    AUDIT_LOG.clear()
    with TestClient(app) as client:
        client.post("/classify", params={"text": "printer is jammed"})
    assert AUDIT_LOG == ["general: printer is jammed"]
