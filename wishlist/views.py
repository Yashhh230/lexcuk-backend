from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import WishlistItem
from .serializers import WishlistItemSerializer
from products.models import Product


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def wishlist_list(request):
    items = WishlistItem.objects.filter(user=request.user).select_related('product')
    return Response(WishlistItemSerializer(items, many=True, context={'request': request}).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def wishlist_toggle(request):
    product_id = request.data.get('product_id')
    try:
        product = Product.objects.get(pk=product_id)
    except Product.DoesNotExist:
        return Response({'message': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
    item, created = WishlistItem.objects.get_or_create(user=request.user, product=product)
    if not created:
        item.delete()
        return Response({'wishlisted': False})
    return Response({'wishlisted': True})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def wishlist_ids(request):
    ids = WishlistItem.objects.filter(user=request.user).values_list('product_id', flat=True)
    return Response(list(ids))
