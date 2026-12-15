import random
from io import BytesIO

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from PIL import Image

from recipes.models import Ingredient, Recipe, RecipeIngredient, Tag
from users.models import User

TEST_USERS = [
    {'email': 'test_user1@example.com', 'username': 'test_user1',
     'first_name': 'Иван', 'last_name': 'Иванов'},
    {'email': 'test_user2@example.com', 'username': 'test_user2',
     'first_name': 'Пётр', 'last_name': 'Петров'},
    {'email': 'test_user3@example.com', 'username': 'test_user3',
     'first_name': 'Анна', 'last_name': 'Сидорова'},
]

RECIPE_NAMES = [
    'Борщ', 'Оладьи', 'Плов', 'Салат Цезарь', 'Омлет с овощами',
    'Паста Карбонара', 'Греческий салат', 'Блины', 'Суп-пюре из тыквы',
    'Запеканка творожная', 'Куриные котлеты', 'Рататуй',
]

TEST_PASSWORD = 'testpass123'


def generate_image(name):
    color = (
        random.randint(0, 255),
        random.randint(0, 255),
        random.randint(0, 255),
    )
    image = Image.new('RGB', (300, 300), color=color)
    buffer = BytesIO()
    image.save(buffer, format='JPEG')
    return ContentFile(buffer.getvalue(), name=f'{name}.jpg')


class Command(BaseCommand):
    help = 'Создаёт тестовых пользователей и тестовые рецепты'

    def handle(self, *args, **options):
        tags = list(Tag.objects.all())
        ingredients = list(Ingredient.objects.all())

        if not tags:
            raise CommandError(
                'Сначала создайте теги, команда не может работать без них.'
            )
        if not ingredients:
            raise CommandError(
                'Сначала выполните load_ingredients — ингредиентов нет.'
            )

        users = []
        for data in TEST_USERS:
            user, _ = User.objects.get_or_create(
                email=data['email'],
                defaults={
                    'username': data['username'],
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                },
            )
            user.set_password(TEST_PASSWORD)
            user.save()
            users.append(user)

        created_count = 0
        for i, name in enumerate(RECIPE_NAMES):
            author = users[i % len(users)]
            recipe, created = Recipe.objects.get_or_create(
                name=name,
                author=author,
                defaults={
                    'text': f'Описание рецепта «{name}».',
                    'cooking_time': random.randint(10, 90),
                    'image': generate_image(f'test_recipe_{i}'),
                },
            )
            if not created:
                continue

            recipe.tags.set(random.sample(tags, k=min(2, len(tags))))
            for ingredient in random.sample(
                ingredients, k=min(4, len(ingredients))
            ):
                RecipeIngredient.objects.create(
                    recipe=recipe,
                    ingredient=ingredient,
                    amount=random.randint(1, 500),
                )
            created_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'Пользователей: {len(users)} (пароль у всех: {TEST_PASSWORD}). '
            f'Создано новых рецептов: {created_count} '
            f'(всего в списке: {len(RECIPE_NAMES)}).'
        ))
