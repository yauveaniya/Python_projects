import django_filters as filters
from django_filters.widgets import BooleanWidget
from rest_framework.filters import SearchFilter

from recipes.models import Recipe, Tag


class IngredientSearchFilter(SearchFilter):
    search_param = 'name'


class RecipeFilter(filters.FilterSet):
    tags = filters.ModelMultipleChoiceFilter(
        field_name='tags__slug',
        to_field_name='slug',
        queryset=Tag.objects.all(),
    )
    is_favorited = filters.BooleanFilter(
        method='filter_by_user_relation', widget=BooleanWidget
    )
    is_in_shopping_cart = filters.BooleanFilter(
        method='filter_by_user_relation', widget=BooleanWidget
    )

    class Meta:
        model = Recipe
        fields = ('author', 'tags')

    def filter_by_user_relation(self, queryset, name, value):
        user = self.request.user
        if not (value and user.is_authenticated):
            return queryset
        relation = 'favorite' if name == 'is_favorited' else 'shoppingcart'
        return queryset.filter(**{f'{relation}__user': user})
