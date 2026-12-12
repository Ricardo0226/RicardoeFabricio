import pytest

from admin_account import create_or_promote_admin
from app import create_app
from database import db
from models import Classroom, User


@pytest.fixture()
def account_app(tmp_path):
    database_path = tmp_path / "admin-account.sqlite"
    test_app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "admin-test-key",
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database_path}",
        }
    )
    with test_app.app_context():
        db.session.add(Classroom(name="INFO4V", description="Turma ativa", active=True))
        db.session.commit()
        yield test_app
        db.drop_all()


def test_create_or_promote_admin_creates_account_with_hashed_password(account_app):
    with account_app.app_context():
        user, created = create_or_promote_admin(
            "Administrador Demonstração",
            "admin.demo@example.com",
            "senha-segura",
        )

        assert created is True
        assert user.role == "admin"
        assert user.check_password("senha-segura")
        assert user.password_hash != "senha-segura"
        assert user.classroom is None


def test_create_or_promote_admin_promotes_existing_student(account_app):
    with account_app.app_context():
        student = User(
            name="Estudante Demonstração",
            email="student.demo@example.com",
            role="student",
        )
        student.set_password("senha-antiga")
        db.session.add(student)
        db.session.commit()
        old_hash = student.password_hash

        user, created = create_or_promote_admin(
            "Administrador Demonstração",
            "student.demo@example.com",
            "senha-nova",
        )

        assert created is False
        assert user.id == student.id
        assert user.role == "admin"
        assert user.check_password("senha-nova")
        assert user.password_hash != old_hash


@pytest.mark.parametrize(
    "name,email,password",
    [
        ("", "admin.demo@example.com", "senha-segura"),
        ("Admin", "admin.demo", "senha-segura"),
        ("Admin", "admin.demo@example.com", "curta"),
    ],
)
def test_create_or_promote_admin_rejects_invalid_input(account_app, name, email, password):
    with account_app.app_context():
        with pytest.raises(ValueError):
            create_or_promote_admin(name, email, password)
        assert User.query.count() == 0
