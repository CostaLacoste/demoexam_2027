from django.db import models
from decimal import Decimal
from django.core.validators import MinLengthValidator

class Category(models.Model):
    category_id = models.AutoField(primary_key=True)
    category_name = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = "categories"
        ordering = ["category_name"]
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.category_name

class Subcategory(models.Model):
    subcategory_id = models.AutoField(primary_key=True)
    subcategory_name = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = "subcategories"
        ordering = ["subcategory_name"]
        verbose_name = "Подкатегория"
        verbose_name_plural = "Подкатегории"

    def __str__(self):
        return self.subcategory_name

class Manufacturer(models.Model):
    manufacturer_id = models.AutoField(primary_key=True)
    manufacturer_name = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = "manufacturers"
        ordering = ["manufacturer_name"]
        verbose_name = "Производитель"
        verbose_name_plural = "Производители"

    def __str__(self):
        return self.manufacturer_name

class Size(models.Model):
    size_id = models.AutoField(primary_key=True)
    size_value = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        unique=True,
        validators=[MinLengthValidator(Decimal("0.1"))],
    )

    class Meta:
        db_table = "sizes"
        ordering = ["size_value"]
        verbose_name = "Размер"
        verbose_name_plural = "Размеры"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(size_value__gt=0),
                name="ck_size_value_positive",
            ),
        ]

    def __str__(self):
        return str(self.size_value).removesuffix(".0")

class Product(models.Model):
    product_id = models.AutoField(primary_key=True)
    product_name = models.CharField(max_length=200)

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
    )
    subcategory = models.ForeignKey(
        Subcategory,
        on_delete=models.PROTECT,
        related_name="products",
    )
    manufacturer = models.ForeignKey(
        Manufacturer,
        on_delete=models.PROTECT,
        related_name="products",
    )

    description = models.TextField()
    composition = models.TextField()

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinLengthValidator(Decimal("0.01"))],
    )

    image_file = models.CharField(
        max_length=255,
        blank=True,
        null=True,
    )

    class Meta:
        db_table = "products"
        ordering = ["product_id"]
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        constraints = [
            models.UniqueConstraint(
                fields=["product_name", "manufacturer"],
                name="uq_product_name_manufacturer",
            ),
            models.CheckConstraint(
                condition=models.Q(price__gt=0),
                name="ck_product_price_positive",
            ),
        ]

    def __str__(self):
        return f"{self.product_name} — {self.manufacturer}"