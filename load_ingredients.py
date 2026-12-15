import csv
import json

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from recipes.models import Ingredient


class Command(BaseCommand):
    help = 'Загружает ингредиенты из CSV или JSON файла в базу данных'

    def add_arguments(self, parser):
        parser.add_argument(
            '--path',
            type=str,
            default=str(
                settings.BASE_DIR.parent / 'data' / 'ingredients.json'
            ),
            help='Путь к файлу с ингредиентами (.csv или .json)',
        )

    def handle(self, *args, **options):
        path = options['path']

        if path.endswith('.json'):
            ingredients = self.read_json(path)
        elif path.endswith('.csv'):
            ingredients = self.read_csv(path)
        else:
            raise CommandError('Поддерживаются только файлы .json и .csv')

        objs = [Ingredient(**item) for item in ingredients]
        created = Ingredient.objects.bulk_create(objs, ignore_conflicts=True)

        self.stdout.write(self.style.SUCCESS(
            f'Загружено {len(created)} из {len(objs)} ингредиентов '
            f'(дубликаты пропущены).'
        ))

    def read_json(self, path):
        with open(path, encoding='utf-8') as f:
            return json.load(f)

    def read_csv(self, path):
        with open(path, encoding='utf-8') as f:
            reader = csv.reader(f)
            return [
                {'name': row[0], 'measurement_unit': row[1]}
                for row in reader if row
            ]
