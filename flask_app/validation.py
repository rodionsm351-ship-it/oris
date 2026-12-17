def validate_password(password):
    if not password:
        return "Password is required"

    if len(password) < 8:
        return "Password should be more 8 symbols"

    if ' ' in password:
        return "Password shouldn't include space"

    return None


def validate_password_confirmation(password, confirm_password):
    if not confirm_password:
        return "Confirm your password"

    if password != confirm_password:
        return "Passwords don't match"

    return None


def validate_username(username):
    if not username:
        return "Enter your username"

    elif ' ' in username:
            return "Username cannot include spaces"

    elif len(username) < 2:
        return "Username is too short"

    return None