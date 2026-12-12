from getpass import getpass

from admin_account import create_or_promote_admin


if __name__ == "__main__":
    name = input("Nome do administrador: ")
    email = input("E-mail do administrador: ")
    password = getpass("Senha do administrador: ")
    confirmation = getpass("Confirme a senha: ")
    if password != confirmation:
        raise SystemExit("As senhas não coincidem.")

    from app import create_app

    app = create_app()
    with app.app_context():
        user, created = create_or_promote_admin(name, email, password)

    action = "criada" if created else "promovida"
    print(f"Conta admin {action}: {user.email}")
