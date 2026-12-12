import re

from database import db
from models import User


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def create_or_promote_admin(name, email, password):
    """Create an admin or promote an existing account in the active database."""
    name = (name or "").strip()
    email = (email or "").strip().lower()

    if len(name) < 2 or len(name) > 120:
        raise ValueError("O nome deve ter entre 2 e 120 caracteres.")
    if not EMAIL_PATTERN.fullmatch(email) or len(email) > 255:
        raise ValueError("Informe um e-mail válido.")
    if len(password or "") < 8:
        raise ValueError("A senha deve ter pelo menos 8 caracteres.")

    user = User.query.filter_by(email=email).first()
    created = user is None
    if created:
        user = User(name=name, email=email, role="admin")
        db.session.add(user)
    else:
        user.name = name
        user.role = "admin"
    user.set_password(password)
    db.session.commit()
    return user, created
