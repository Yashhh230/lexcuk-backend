from rest_framework import serializers
from .models import Product, ProductImage, ProductVariant


class ProductImageSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'order']

    def get_image(self, obj):
        import os
        name = obj.image.name if obj.image else ''
        cloud = os.getenv('CLOUDINARY_CLOUD_NAME', '')
        if cloud and name and not name.startswith('http'):
            return f'https://res.cloudinary.com/{cloud}/image/upload/{name}'
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(obj.image.url)
        return obj.image.url


class ProductVariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVariant
        fields = ['id', 'size', 'price', 'stock']


class ProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)
    min_price = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = ['id', 'name', 'slug', 'description', 'category', 'coming_soon', 'featured', 'images', 'variants', 'min_price', 'created_at']


class ProductWriteSerializer(serializers.ModelSerializer):
    variants = ProductVariantSerializer(many=True)

    class Meta:
        model = Product
        fields = ['name', 'slug', 'description', 'category', 'coming_soon', 'featured', 'variants']

    def create(self, validated_data):
        variants_data = validated_data.pop('variants', [])
        product = Product.objects.create(**validated_data)
        for v in variants_data:
            ProductVariant.objects.create(product=product, **v)
        return product

    def update(self, instance, validated_data):
        variants_data = validated_data.pop('variants', None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        if variants_data is not None:
            instance.variants.all().delete()
            for v in variants_data:
                ProductVariant.objects.create(product=instance, **v)
        return instance
