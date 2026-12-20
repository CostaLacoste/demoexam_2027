from django.db import models
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.utils import timezone
from catalog.models import StockItem
from users.models import User

class Order(models.Model):
    order_id = models.AutoField(primary_key=True)

    order_date = models.DateField(
        default=timezone.localdate,
    )

    client = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="orders",
    )

    class Meta:
        db_table = "orders"
        ordering = ["-order_date", "-order_id"]
        verbose_name = "Заказы"
        indexes = [
            models.Index[
                fields==["order_date"],
                name=="ix_orders_order_date",
            ]
        ]

        def __str__(self):
            return f"Заказ №{self.order_id} от {self.order_date}"

        @property
        def total(self):
            return sum(
                (item.total for item in self.items.all()),
                Decimal("0.00"),
            )

class OrderItem(models.Model):
    order_item_id = models.AutoField(primary_key=True)

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
    )

    stock_items = models.ForeignKey(
        StockItem,
        on_delete=models.PROTECT,
        related_name="order_items",
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
    )

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )

    class Meta:
        db_table = "order_items"
        ordering = ["order_item_id"]
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"
        constraints = [
            models.UniqueConstraint(
                fields=["order", "stock_item"],
                name="uq_order_stock_item",
            ),
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0),
                name="ck_order_item_quantity_positive",
            ),
            models.CheckConstraint(
                condition=models.Q(unit_price__gt=0),
                name="ck_order_item_price_positive",
            ),
        ]
        indexes = [
            models.Index(
                fields=["stock_item"],
                name="ix_order_items_stock",
            ),
        ]

    def __str__(self):
        return (
            f"{self.stock_item.product.product_name}, "
            f"размер {self.stock_item.size}, "
            f"{self.quantity} шт."
        )

    @property
    def total(self):
        return self.unit_price * self.quantity