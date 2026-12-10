from datetime import datetime

from app import create_app
from database import db
from demo_data import seed_demo_data
from models import Classroom, Event


def test_seed_demo_data_creates_two_active_classrooms_and_events(tmp_path):
    database_path = tmp_path / "demo.sqlite"
    test_app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "demo-test-key",
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database_path}",
        }
    )

    with test_app.app_context():
        result = seed_demo_data()

        assert result["created_classrooms"] == 2
        assert result["created_events"] == 2
        assert {classroom.name for classroom in Classroom.query.all()} == {"INFO4V", "INFO3M"}
        assert all(classroom.active for classroom in Classroom.query.all())
        assert {event.classroom.name for event in Event.query.all()} == {"INFO4V", "INFO3M"}
        assert all(event.start_at < event.end_at for event in Event.query.all())
        assert test_app.test_client().post(
            "/register",
            data={
                "name": "Estudante Demonstração",
                "email": "demo.student@example.com",
                "password": "senha-segura",
            },
        ).status_code == 302

        db.drop_all()


def test_seed_demo_data_is_idempotent_and_repairs_inactive_classroom(tmp_path):
    database_path = tmp_path / "demo-idempotent.sqlite"
    test_app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "demo-test-key",
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database_path}",
        }
    )

    with test_app.app_context():
        first = seed_demo_data()
        classroom = Classroom.query.filter_by(name="INFO4V").one()
        classroom.active = False
        Event.query.filter_by(
            title="Apresentação do ClassSync", classroom_id=classroom.id
        ).one().description = "Descrição alterada"
        db.session.commit()

        second = seed_demo_data()

        assert first["created_classrooms"] == 2
        assert first["created_events"] == 2
        assert second["created_classrooms"] == 0
        assert second["created_events"] == 0
        assert second["updated_classrooms"] == 1
        assert second["updated_events"] == 1
        assert Classroom.query.filter_by(name="INFO4V", active=True).count() == 1
        assert Event.query.filter_by(title="Apresentação do ClassSync").one().description == (
            "Demonstração do calendário e dos perfis de acesso."
        )

        db.drop_all()
