from app import create_app
from demo_data import seed_demo_data


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        result = seed_demo_data()
    print(
        "Turmas: {created_classrooms} criadas, {updated_classrooms} atualizadas; "
        "eventos: {created_events} criados, {updated_events} atualizados.".format(**result)
    )
