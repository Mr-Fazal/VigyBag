from dataclasses import dataclass

@dataclass
class LoginForm:
    email: str
    password: str

@dataclass
class RegisterForm:
    name: str
    email: str
    password: str
    confirm_password: str
