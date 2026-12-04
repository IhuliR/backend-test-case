from django.db.models import Exists, OuterRef, Prefetch
from rest_framework import generics
from rest_framework.permissions import AllowAny

from foods.api.v1.serializers import FoodListSerializer
from foods.models import Food, FoodCategory


class PublishedFoodList(generics.ListAPIView):
    serializer_class = FoodListSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        published_foods = Food.objects.filter(is_publish=True)

        return FoodCategory.objects.filter(
            Exists(published_foods.filter(category_id=OuterRef('pk')))
        ).prefetch_related(
            Prefetch(
                'food',
                queryset=published_foods.prefetch_related('additional'),
            )
        )
