from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from .models import Product, ProductImage
from .serializers import ProductSerializer, ProductWriteSerializer
import json


def is_admin(user):
    return user.is_authenticated and user.role == 'admin'


@api_view(['GET'])
@permission_classes([AllowAny])
def product_list(request):
    qs = Product.objects.all()
    category = request.query_params.get('category')
    coming_soon = request.query_params.get('coming_soon')
    size = request.query_params.get('size')
    if category:
        qs = qs.filter(category=category)
    if size:
        qs = qs.filter(variants__size=size).distinct()
    if coming_soon is not None:
        qs = qs.filter(coming_soon=coming_soon == 'true')
    return Response(ProductSerializer(qs, many=True, context={'request': request}).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def product_detail(request, slug):
    try:
        product = Product.objects.get(slug=slug)
    except Product.DoesNotExist:
        return Response({'message': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    return Response(ProductSerializer(product, context={'request': request}).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def product_create(request):
    if not is_admin(request.user):
        return Response({'message': 'Admin only'}, status=status.HTTP_403_FORBIDDEN)
    variants = json.loads(request.data.get('variants', '[]'))
    data = {k: v for k, v in request.data.items() if k not in ('variants', 'images')}
    data['variants'] = variants
    serializer = ProductWriteSerializer(data=data)
    if serializer.is_valid():
        product = serializer.save()
        for i, img in enumerate(request.FILES.getlist('images')):
            ProductImage.objects.create(product=product, image=img, order=i)
        return Response(ProductSerializer(product, context={'request': request}).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def product_update(request, pk):
    if not is_admin(request.user):
        return Response({'message': 'Admin only'}, status=status.HTTP_403_FORBIDDEN)
    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return Response({'message': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    variants = json.loads(request.data.get('variants', 'null'))
    data = {k: v for k, v in request.data.items() if k not in ('variants', 'images')}
    if variants is not None:
        data['variants'] = variants
    serializer = ProductWriteSerializer(product, data=data, partial=True)
    if serializer.is_valid():
        product = serializer.save()
        if request.FILES.getlist('images'):
            product.images.all().delete()
            for i, img in enumerate(request.FILES.getlist('images')):
                ProductImage.objects.create(product=product, image=img, order=i)
        return Response(ProductSerializer(product, context={'request': request}).data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def product_delete(request, pk):
    if not is_admin(request.user):
        return Response({'message': 'Admin only'}, status=status.HTTP_403_FORBIDDEN)
    try:
        Product.objects.get(pk=pk).delete()
    except Product.DoesNotExist:
        return Response({'message': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    return Response({'message': 'Deleted'})
