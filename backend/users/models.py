from django.db import models
from django.core.validators import RegexValidator

class Role(models.Model):
    ADMIN = "Администратор"
    MANAGER = "Менеджер"
    CLIENT = "Авторизованный пользователь"

    role_id = models.AutoField(primary_key=True)
    role_name = models.CharField(max_length=50, unique=True)

    class Meta:
        db_table = "roles"
        verbose_name = "Роль"
        verbose_name_plural = "Роли"

    def __str__(self):
        return self.role_name

class User(models.Model):
    used_id = models.AutoField(primary_key=True)
    last_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    patronymic = models.CharField(
        max_length=100,
        blank=True,
        null=True,
    )
    login = models.CharField(
        max_length=50,
        unique=True,
        validators=[
            RegexValidator(
                regex=r"^[A-Za-z0-9.-]+$",
                message="Логин может содержать латинские буквы, цифры, точку, дефис и подчёркиевание.",
            )
        ],
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name="users",
    )
    class Meta:
        db_table = "users"
        ordering = ["last_name", "first_name"]
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
    def __str__(self):
        return f"{self.full_name} ({self.login})"

    @property
    def full_name(self):
        parts = [self.last_name, self.first_name, self.patronymic]
        return " ".join(part for part in parts if part)

    @property
    def is_auth(self):
        return True

    @property
    def can_order(self):
        return True

    @property
    def can_manage_orders(self):
        return self.role.role_name in {Role.MANAGER, Role.ADMIN}

    @property
    def can_edit_orders(self):
        return self.role.role_name == Role.ADMIN