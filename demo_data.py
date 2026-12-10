from datetime import datetime

from database import db
from models import Classroom, Event


DEMO_CLASSROOMS = {
    "INFO4V": "Turma de demonstração INFO4V",
    "INFO3M": "Turma de demonstração INFO3M",
}

DEMO_EVENTS = (
    {
        "classroom": "INFO4V",
        "title": "Apresentação do ClassSync",
        "description": "Demonstração do calendário e dos perfis de acesso.",
        "category": "Apresentação",
        "start_at": datetime(2026, 12, 14, 19, 0),
        "end_at": datetime(2026, 12, 14, 20, 0),
    },
    {
        "classroom": "INFO3M",
        "title": "Revisão do projeto",
        "description": "Revisão dos eventos cadastrados no calendário.",
        "category": "Trabalho",
        "start_at": datetime(2026, 12, 15, 19, 0),
        "end_at": datetime(2026, 12, 15, 20, 0),
    },
)


def seed_demo_data():
    """Create or update the fixed demonstration classrooms and events."""
    classrooms = {}
    created_classrooms = 0
    updated_classrooms = 0

    for name, description in DEMO_CLASSROOMS.items():
        classroom = Classroom.query.filter_by(name=name).first()
        if classroom is None:
            classroom = Classroom(name=name, description=description, active=True)
            db.session.add(classroom)
            created_classrooms += 1
        elif classroom.description != description or not classroom.active:
            classroom.description = description
            classroom.active = True
            updated_classrooms += 1
        classrooms[name] = classroom

    db.session.flush()

    created_events = 0
    updated_events = 0
    for event_data in DEMO_EVENTS:
        classroom = classrooms[event_data["classroom"]]
        event = Event.query.filter_by(
            title=event_data["title"], classroom_id=classroom.id
        ).first()
        values = {
            key: value
            for key, value in event_data.items()
            if key != "classroom"
        }
        if event is None:
            db.session.add(Event(**values, classroom=classroom))
            created_events += 1
        elif any(getattr(event, key) != value for key, value in values.items()):
            for key, value in values.items():
                setattr(event, key, value)
            updated_events += 1

    db.session.commit()
    return {
        "created_classrooms": created_classrooms,
        "updated_classrooms": updated_classrooms,
        "created_events": created_events,
        "updated_events": updated_events,
        "classrooms": list(DEMO_CLASSROOMS),
    }
