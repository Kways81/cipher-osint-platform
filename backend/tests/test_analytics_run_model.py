import uuid

from app.models.analytics_run import AnalyticsRun


def test_analytics_run_defaults():
    run = AnalyticsRun(case_id=uuid.uuid4())
    assert run.status == "pending"
    assert run.network_paths is None
    assert run.error is None
    assert run.ran_at is None
    assert run.id is not None
    assert run.created_at is not None
