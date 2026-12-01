from django.core.management.base import BaseCommand
from products.models import Product, ProductImage

IMAGES = [
    ('products/cooker_angle1.png', 0),
    ('products/cooker_angle2.png', 1),
    ('products/cooker_angle3.png', 2),
    ('products/cooker_angle4.png', 3),
]


class Command(BaseCommand):
    help = 'Assign product images to all products (clears existing images first).'

    def handle(self, *args, **options):
        products = Product.objects.all()
        if not products.exists():
            self.stdout.write(self.style.ERROR('No products found. Run seed_products first.'))
            return

        for product in products:
            product.images.all().delete()
            for path, order in IMAGES:
                ProductImage.objects.create(product=product, image=path, order=order)
            self.stdout.write(f'  Images set: {product.name}')

        self.stdout.write(self.style.SUCCESS(f'Done — {products.count()} products updated.'))
