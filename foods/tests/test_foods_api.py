from decimal import Decimal

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from foods.models import Food, FoodCategory


class FoodsAPIContractTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.url = reverse('foods:food-list')
        cls.published_category = FoodCategory.objects.create(
            name_ru='Напитки',
            name_en='Drinks',
            name_ch='饮料',
            order_id=10,
        )
        cls.empty_category = FoodCategory.objects.create(
            name_ru='Пустая категория'
        )
        cls.unpublished_category = FoodCategory.objects.create(
            name_ru='Снято с продажи'
        )

        cls.tea = Food.objects.create(
            category=cls.published_category,
            internal_code=100,
            code=1,
            name_ru='Чай',
            description_ru='Чай 100 гр',
            description_en='Tea 100 g',
            description_ch='茶 100 克',
            is_vegan=True,
            is_special=False,
            cost=Decimal('123.00'),
            is_publish=True,
        )
        cls.coffee = Food.objects.create(
            category=cls.published_category,
            internal_code=200,
            code=2,
            name_ru='Кофе',
            description_ru=None,
            description_en=None,
            description_ch=None,
            is_vegan=False,
            is_special=True,
            cost=Decimal('45.50'),
            is_publish=True,
        )
        cls.unpublished_additional = Food.objects.create(
            category=cls.published_category,
            internal_code=987654,
            code=3,
            name_ru='Сироп',
            cost=Decimal('10.00'),
            is_publish=False,
        )
        Food.objects.create(
            category=cls.unpublished_category,
            internal_code=300,
            code=4,
            name_ru='Архивное блюдо',
            cost=Decimal('99.00'),
            is_publish=False,
        )
        cls.tea.additional.add(cls.unpublished_additional)

    def get_payload(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        return response, response.json()

    def test_public_get_returns_json_list_without_pagination(self):
        response, payload = self.get_payload()

        self.assertEqual(response.headers['Content-Type'], 'application/json')
        self.assertIsInstance(payload, list)

    def test_response_fields_types_and_values_match_contract(self):
        _, payload = self.get_payload()
        category = payload[0]
        foods = {food['internal_code']: food for food in category['foods']}

        self.assertEqual(
            set(category),
            {'id', 'name_ru', 'name_en', 'name_ch', 'order_id', 'foods'},
        )
        self.assertEqual(category['id'], self.published_category.pk)
        self.assertEqual(category['name_ru'], 'Напитки')
        self.assertEqual(category['name_en'], 'Drinks')
        self.assertEqual(category['name_ch'], '饮料')
        self.assertEqual(category['order_id'], 10)
        self.assertIsInstance(category['id'], int)
        self.assertIsInstance(category['name_ru'], str)
        self.assertIsInstance(category['order_id'], int)
        self.assertIsInstance(category['foods'], list)

        self.assertEqual(
            foods[100],
            {
                'internal_code': 100,
                'code': 1,
                'name_ru': 'Чай',
                'description_ru': 'Чай 100 гр',
                'description_en': 'Tea 100 g',
                'description_ch': '茶 100 克',
                'is_vegan': True,
                'is_special': False,
                'cost': '123.00',
                'additional': [987654],
            },
        )
        self.assertEqual(
            foods[200],
            {
                'internal_code': 200,
                'code': 2,
                'name_ru': 'Кофе',
                'description_ru': None,
                'description_en': None,
                'description_ch': None,
                'is_vegan': False,
                'is_special': True,
                'cost': '45.50',
                'additional': [],
            },
        )

        tea = foods[100]
        self.assertIsInstance(tea['internal_code'], int)
        self.assertIsInstance(tea['code'], int)
        self.assertIsInstance(tea['name_ru'], str)
        self.assertIsInstance(tea['description_ru'], str)
        self.assertIsInstance(tea['description_en'], str)
        self.assertIsInstance(tea['description_ch'], str)
        self.assertIsInstance(tea['is_vegan'], bool)
        self.assertIsInstance(tea['is_special'], bool)
        self.assertIsInstance(tea['cost'], str)
        self.assertIsInstance(tea['additional'], list)
        self.assertTrue(
            all(isinstance(code, int) for code in tea['additional'])
        )

    def test_category_with_published_foods_is_returned(self):
        _, payload = self.get_payload()

        returned_ids = {category['id'] for category in payload}
        self.assertIn(self.published_category.pk, returned_ids)

    def test_mixed_category_contains_only_published_foods(self):
        _, payload = self.get_payload()

        returned_codes = [food['internal_code'] for food in payload[0]['foods']]
        self.assertCountEqual(returned_codes, [100, 200])
        self.assertEqual(len(returned_codes), 2)

    def test_category_without_foods_is_excluded(self):
        _, payload = self.get_payload()

        returned_ids = {category['id'] for category in payload}
        self.assertNotIn(self.empty_category.pk, returned_ids)

    def test_category_with_only_unpublished_foods_is_excluded(self):
        _, payload = self.get_payload()

        returned_ids = {category['id'] for category in payload}
        self.assertNotIn(self.unpublished_category.pk, returned_ids)

    def test_category_is_not_duplicated_for_multiple_published_foods(self):
        _, payload = self.get_payload()

        matching_categories = [
            category
            for category in payload
            if category['id'] == self.published_category.pk
        ]
        self.assertEqual(len(matching_categories), 1)

    def test_additional_uses_internal_code_and_keeps_unpublished_food(self):
        _, payload = self.get_payload()
        foods = {food['internal_code']: food for food in payload[0]['foods']}

        self.assertNotEqual(
            self.unpublished_additional.pk,
            self.unpublished_additional.internal_code,
        )
        self.assertEqual(foods[100]['additional'], [987654])
        self.assertNotEqual(
            foods[100]['additional'],
            [self.unpublished_additional.pk],
        )

    def test_additional_is_empty_when_no_related_foods_exist(self):
        _, payload = self.get_payload()
        foods = {food['internal_code']: food for food in payload[0]['foods']}

        self.assertEqual(foods[200]['additional'], [])

    def test_cost_is_serialized_as_two_decimal_string(self):
        _, payload = self.get_payload()
        foods = {food['internal_code']: food for food in payload[0]['foods']}

        self.assertEqual(foods[100]['cost'], '123.00')
        self.assertEqual(foods[200]['cost'], '45.50')

    def test_write_methods_are_not_allowed(self):
        for method in ('post', 'put', 'patch', 'delete'):
            with self.subTest(method=method):
                response = getattr(self.client, method)(
                    self.url,
                    {},
                    format='json',
                )
                self.assertEqual(
                    response.status_code,
                    status.HTTP_405_METHOD_NOT_ALLOWED,
                )


class FoodsAPIEmptyStateTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.url = reverse('foods:food-list')

    def test_empty_database_returns_empty_list(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json(), [])

    def test_database_without_published_foods_returns_empty_list(self):
        category = FoodCategory.objects.create(name_ru='Архив')
        Food.objects.create(
            category=category,
            internal_code=400,
            code=1,
            name_ru='Скрытое блюдо',
            cost=Decimal('1.00'),
            is_publish=False,
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json(), [])


class FoodsAPICategoryOrderingTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.url = reverse('foods:food-list')
        category_data = (
            ('Zulu', 1),
            ('Alpha', 30),
            ('Mike', 20),
        )
        for index, (name, order_id) in enumerate(category_data):
            category = FoodCategory.objects.create(
                name_ru=name,
                order_id=order_id,
            )
            Food.objects.create(
                category=category,
                internal_code=500 + index,
                code=index,
                name_ru=f'Блюдо {name}',
                cost=Decimal('1.00'),
            )

    def test_categories_follow_model_ordering(self):
        response = self.client.get(self.url)
        payload = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            [category['name_ru'] for category in payload],
            ['Alpha', 'Mike', 'Zulu'],
        )


class FoodsAPIQueryCountTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.url = reverse('foods:food-list')
        category = FoodCategory.objects.create(name_ru='Базовая категория')
        source = Food.objects.create(
            category=category,
            internal_code=1000,
            code=1,
            name_ru='Основное блюдо',
            cost=Decimal('10.00'),
        )
        additional = Food.objects.create(
            category=category,
            internal_code=1001,
            code=2,
            name_ru='Дополнение',
            cost=Decimal('1.00'),
            is_publish=False,
        )
        source.additional.add(additional)

    def test_small_response_uses_three_queries(self):
        with self.assertNumQueries(3):
            response = self.client.get(self.url)
            payload = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(payload), 1)
        self.assertEqual(len(payload[0]['foods']), 1)
        self.assertEqual(payload[0]['foods'][0]['internal_code'], 1000)
        self.assertEqual(payload[0]['foods'][0]['additional'], [1001])

    def test_larger_response_still_uses_three_queries(self):
        expected_additional_by_code = {1000: [1001]}
        for category_index in range(6):
            category = FoodCategory.objects.create(
                name_ru=f'Категория {category_index}'
            )
            additional_foods = [
                Food.objects.create(
                    category=category,
                    internal_code=10000 + category_index * 100 + offset,
                    code=offset,
                    name_ru=f'Дополнение {category_index}-{offset}',
                    cost=Decimal('1.00'),
                    is_publish=False,
                )
                for offset in (90, 91)
            ]
            additional_codes = [food.internal_code for food in additional_foods]
            for food_index in range(4):
                internal_code = 10000 + category_index * 100 + food_index
                food = Food.objects.create(
                    category=category,
                    internal_code=internal_code,
                    code=food_index,
                    name_ru=f'Блюдо {category_index}-{food_index}',
                    cost=Decimal('10.00'),
                )
                food.additional.add(*additional_foods)
                expected_additional_by_code[internal_code] = additional_codes

        with self.assertNumQueries(3):
            response = self.client.get(self.url)
            payload = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(payload), 7)
        returned_foods = [
            food for category in payload for food in category['foods']
        ]
        returned_codes = [food['internal_code'] for food in returned_foods]
        self.assertEqual(len(returned_foods), 25)
        self.assertEqual(len(returned_codes), len(set(returned_codes)))
        self.assertCountEqual(returned_codes, expected_additional_by_code)
        for food in returned_foods:
            with self.subTest(internal_code=food['internal_code']):
                self.assertCountEqual(
                    food['additional'],
                    expected_additional_by_code[food['internal_code']],
                )
