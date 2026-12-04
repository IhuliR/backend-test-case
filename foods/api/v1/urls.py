from django.urls import path

from foods.api.v1.views import PublishedFoodList

app_name = 'foods'

urlpatterns = [
    path('foods/', PublishedFoodList.as_view(), name='food-list'),
]
