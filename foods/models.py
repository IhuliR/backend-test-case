from django.db import models
from model_utils.models import TimeStampedModel

from foods.constants import (
    MAX_FOOD_CATEGORY_NAME_LENGTH,
    MAX_FOOD_DESCRIPTION_LENGTH,
    MAX_FOOD_NAME_LENGTH,
)


class FoodCategory(TimeStampedModel):
    name_ru = models.CharField(
        verbose_name='Название на русском',
        max_length=MAX_FOOD_CATEGORY_NAME_LENGTH,
        unique=True,
    )
    name_en = models.CharField(
        verbose_name='Название на английском',
        max_length=MAX_FOOD_CATEGORY_NAME_LENGTH,
        unique=True,
        blank=True,
        null=True,
    )
    name_ch = models.CharField(
        verbose_name='Название на китайском',
        max_length=MAX_FOOD_CATEGORY_NAME_LENGTH,
        unique=True,
        blank=True,
        null=True,
    )
    order_id = models.SmallIntegerField(default=10, blank=True, null=True)

    def __str__(self):
        return self.name_ru

    class Meta:
        verbose_name = 'Раздел меню'
        verbose_name_plural = 'Разделы меню'
        ordering = ('name_ru', 'order_id')


class Food(TimeStampedModel):
    category = models.ForeignKey(
        FoodCategory,
        verbose_name='Раздел меню',
        related_name='food',
        on_delete=models.CASCADE,
    )

    is_vegan = models.BooleanField(
        verbose_name='Вегетарианское меню', default=False
    )
    is_special = models.BooleanField(
        verbose_name='Специальное предложение', default=False
    )

    code = models.IntegerField(verbose_name='Код поставщика')
    internal_code = models.IntegerField(
        verbose_name='Код в приложении', unique=True, null=True, blank=True
    )

    name_ru = models.CharField(
        verbose_name='Название на русском', max_length=MAX_FOOD_NAME_LENGTH
    )
    description_ru = models.CharField(
        verbose_name='Описание на русском',
        max_length=MAX_FOOD_DESCRIPTION_LENGTH,
        blank=True,
        null=True,
    )
    description_en = models.CharField(
        verbose_name='Описание на английском',
        max_length=MAX_FOOD_DESCRIPTION_LENGTH,
        blank=True,
        null=True,
    )
    description_ch = models.CharField(
        verbose_name='Описание на китайском',
        max_length=MAX_FOOD_DESCRIPTION_LENGTH,
        blank=True,
        null=True,
    )

    cost = models.DecimalField(
        verbose_name='Цена', max_digits=10, decimal_places=2
    )

    is_publish = models.BooleanField(verbose_name='Опубликовано', default=True)

    additional = models.ManyToManyField(
        'self',
        verbose_name='Дополнительные товары',
        symmetrical=False,
        related_name='additional_from',
        blank=True,
    )

    def __str__(self):
        return self.name_ru
