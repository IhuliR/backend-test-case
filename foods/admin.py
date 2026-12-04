from django.contrib import admin

from foods.models import Food, FoodCategory


@admin.register(FoodCategory)
class FoodCategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name_ru', 'order_id')
    search_fields = ('name_ru',)


@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):
    list_display = (
        'internal_code',
        'name_ru',
        'category',
        'cost',
        'is_publish',
    )
    list_filter = ('is_publish', 'category', 'is_vegan', 'is_special')
    search_fields = ('name_ru', 'internal_code')
    filter_horizontal = ('additional',)
