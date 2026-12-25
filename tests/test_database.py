import os
from app.services import database

def test_add_and_update_application(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "test.db"))
    database.init_db()
    database.add_application({"company":"DemoCo","role":"Data Engineer","location":"Pune"}, 75)
    rows = database.get_applications()
    assert len(rows) == 1
    assert rows[0]["company"] == "DemoCo"
    database.update_status(rows[0]["id"], "Applied")
    assert database.get_applications()[0]["status"] == "Applied"
