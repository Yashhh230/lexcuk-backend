from django.core.management.base import BaseCommand
from products.models import Product, ProductVariant, ProductImage
from django.utils.text import slugify


PRODUCTS = [
    # Neo Plus
    {
        'name': 'Lexcuk Neo Plus 1.5 Litre Triply Pressure Cooker',
        'slug': 'lexcuk-neo-plus-1-5-litre',
        'category': 'Neo Plus',
        'size': '1.5 Litre',
        'price': 1299,
        'description': (
            'Lexcuk Neo Plus Triply Stainless Steel Pressure Cooker, 1.5 Litre. '
            'Plain body, 2.5 mm triply body, SS304 food-grade interior, stainless steel outer lid. '
            'Five-cooktop compatibility: gas, induction, halogen, ceramic and electric. '
            '5 year manufacturing warranty. ISI marked IS 2347:2023.'
        ),
    },
    {
        'name': 'Lexcuk Neo Plus 2 Litre Triply Pressure Cooker',
        'slug': 'lexcuk-neo-plus-2-litre',
        'category': 'Neo Plus',
        'size': '2 Litre',
        'price': 1499,
        'description': (
            'Lexcuk Neo Plus Triply Stainless Steel Pressure Cooker, 2 Litre. '
            'Plain body, 2.5 mm triply body, SS304 food-grade interior, stainless steel outer lid. '
            'Five-cooktop compatibility: gas, induction, halogen, ceramic and electric. '
            '5 year manufacturing warranty. ISI marked IS 2347:2023.'
        ),
    },
    {
        'name': 'Lexcuk Neo Plus 3 Litre Triply Pressure Cooker',
        'slug': 'lexcuk-neo-plus-3-litre',
        'category': 'Neo Plus',
        'size': '3 Litre',
        'price': 1799,
        'description': (
            'Lexcuk Neo Plus Triply Stainless Steel Pressure Cooker, 3 Litre. '
            'Plain body, 2.5 mm triply body, SS304 food-grade interior, stainless steel outer lid. '
            'Five-cooktop compatibility: gas, induction, halogen, ceramic and electric. '
            '5 year manufacturing warranty. ISI marked IS 2347:2023.'
        ),
    },
    {
        'name': 'Lexcuk Neo Plus 5 Litre Triply Pressure Cooker',
        'slug': 'lexcuk-neo-plus-5-litre',
        'category': 'Neo Plus',
        'size': '5 Litre',
        'price': 2299,
        'description': (
            'Lexcuk Neo Plus Triply Stainless Steel Pressure Cooker, 5 Litre. '
            'Plain body, 2.5 mm triply body, SS304 food-grade interior, stainless steel outer lid. '
            'Five-cooktop compatibility: gas, induction, halogen, ceramic and electric. '
            '5 year manufacturing warranty. ISI marked IS 2347:2023.'
        ),
    },
    # Liza Bliss
    {
        'name': 'Lexcuk Liza Bliss 1.5 Litre Triply Pressure Cooker',
        'slug': 'lexcuk-liza-bliss-1-5-litre',
        'category': 'Liza Bliss',
        'size': '1.5 Litre',
        'price': 1199,
        'description': (
            'Lexcuk Liza Bliss Triply Stainless Steel Pressure Cooker, 1.5 Litre. '
            'Plain body, 2.5 mm triply body, SS304 food-grade interior, stainless steel lid. '
            'Five-cooktop compatibility: gas, induction, halogen, ceramic and electric. '
            '5 year manufacturing warranty. ISI marked IS 2347:2023.'
        ),
    },
    {
        'name': 'Lexcuk Liza Bliss 2 Litre Triply Pressure Cooker',
        'slug': 'lexcuk-liza-bliss-2-litre',
        'category': 'Liza Bliss',
        'size': '2 Litre',
        'price': 1399,
        'description': (
            'Lexcuk Liza Bliss Triply Stainless Steel Pressure Cooker, 2 Litre. '
            'Plain body, 2.5 mm triply body, SS304 food-grade interior, stainless steel lid. '
            'Five-cooktop compatibility: gas, induction, halogen, ceramic and electric. '
            '5 year manufacturing warranty. ISI marked IS 2347:2023.'
        ),
    },
    {
        'name': 'Lexcuk Liza Bliss 3 Litre Triply Pressure Cooker',
        'slug': 'lexcuk-liza-bliss-3-litre',
        'category': 'Liza Bliss',
        'size': '3 Litre',
        'price': 1699,
        'description': (
            'Lexcuk Liza Bliss Triply Stainless Steel Pressure Cooker, 3 Litre. '
            'Plain body, 2.5 mm triply body, SS304 food-grade interior, stainless steel lid. '
            'Five-cooktop compatibility: gas, induction, halogen, ceramic and electric. '
            '5 year manufacturing warranty. ISI marked IS 2347:2023.'
        ),
    },
    {
        'name': 'Lexcuk Liza Bliss 5 Litre Triply Pressure Cooker',
        'slug': 'lexcuk-liza-bliss-5-litre',
        'category': 'Liza Bliss',
        'size': '5 Litre',
        'price': 2199,
        'description': (
            'Lexcuk Liza Bliss Triply Stainless Steel Pressure Cooker, 5 Litre. '
            'Plain body, 2.5 mm triply body, SS304 food-grade interior, stainless steel lid. '
            'Five-cooktop compatibility: gas, induction, halogen, ceramic and electric. '
            '5 year manufacturing warranty. ISI marked IS 2347:2023.'
        ),
    },
]


class Command(BaseCommand):
    help = 'Seed 8 individual LEXCUK products (Neo Plus + Liza Bliss, 4 sizes each). Clears existing products first.'

    def add_arguments(self, parser):
        parser.add_argument('--clear', action='store_true', help='Delete all existing products before seeding')

    def handle(self, *args, **options):
        if options['clear']:
            deleted, _ = Product.objects.all().delete()
            self.stdout.write(f'Cleared {deleted} existing products.')

        for data in PRODUCTS:
            product, created = Product.objects.get_or_create(
                slug=data['slug'],
                defaults={
                    'name': data['name'],
                    'category': data['category'],
                    'description': data['description'],
                    'coming_soon': False,
                },
            )
            if created:
                self.stdout.write(f'  Created: {product.name}')
                ProductVariant.objects.create(
                    product=product,
                    size=data['size'],
                    price=data['price'],
                    stock=50,
                )
            else:
                self.stdout.write(f'  Exists:  {product.name}')

        self.stdout.write(self.style.SUCCESS('Seed complete — 8 products.'))
