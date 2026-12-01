import hmac
import hashlib
import razorpay
from django.conf import settings
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from .models import Order, OrderItem
from .serializers import OrderSerializer, CreateOrderSerializer

rp_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


@api_view(['POST'])
@permission_classes([AllowAny])
def create_order(request):
    ser = CreateOrderSerializer(data=request.data)
    if not ser.is_valid():
        return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)
    d = ser.validated_data

    items = d.pop('items')
    subtotal = sum(i['price'] * i['qty'] for i in items)
    shipping_charge = 0 if subtotal >= 999 else 99
    total = subtotal + shipping_charge

    order = Order.objects.create(
        user=request.user if request.user.is_authenticated else None,
        guest_email=d.get('guest_email', ''),
        shipping_name=d['shipping_name'], shipping_phone=d['shipping_phone'],
        shipping_line1=d['shipping_line1'], shipping_line2=d.get('shipping_line2', ''),
        shipping_city=d['shipping_city'], shipping_state=d['shipping_state'],
        shipping_pincode=d['shipping_pincode'],
        payment_method=d['payment_method'],
        subtotal=subtotal, shipping_charge=shipping_charge, total=total,
    )

    for item in items:
        OrderItem.objects.create(order=order, **item)

    if d['payment_method'] == 'razorpay':
        rp_order = rp_client.order.create({'amount': int(total * 100), 'currency': 'INR', 'receipt': f'order_{order.pk}'})
        order.razorpay_order_id = rp_order['id']
        order.save()
        return Response({'order': OrderSerializer(order).data, 'razorpay_order_id': rp_order['id'], 'amount': rp_order['amount'], 'currency': 'INR'}, status=status.HTTP_201_CREATED)

    return Response({'order': OrderSerializer(order).data}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def verify_payment(request):
    rp_order_id = request.data.get('razorpay_order_id', '')
    rp_payment_id = request.data.get('razorpay_payment_id', '')
    rp_signature = request.data.get('razorpay_signature', '')
    msg = f'{rp_order_id}|{rp_payment_id}'
    expected = hmac.HMAC(settings.RAZORPAY_KEY_SECRET.encode(), msg.encode(), hashlib.sha256).hexdigest()
    if expected != rp_signature:
        return Response({'message': 'Payment verification failed'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        order = Order.objects.get(razorpay_order_id=rp_order_id)
        order.payment_status = 'paid'
        order.razorpay_payment_id = rp_payment_id
        order.order_status = 'confirmed'
        order.save()
        return Response({'message': 'Verified', 'order': OrderSerializer(order).data})
    except Order.DoesNotExist:
        return Response({'message': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_orders(request):
    orders = Order.objects.filter(user=request.user)
    return Response(OrderSerializer(orders, many=True).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def order_detail(request, pk):
    try:
        order = Order.objects.get(pk=pk)
    except Order.DoesNotExist:
        return Response({'message': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    return Response(OrderSerializer(order).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def all_orders(request):
    if request.user.role != 'admin':
        return Response({'message': 'Admin only'}, status=status.HTTP_403_FORBIDDEN)
    orders = Order.objects.select_related('user').all()
    return Response(OrderSerializer(orders, many=True).data)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_order_status(request, pk):
    if request.user.role != 'admin':
        return Response({'message': 'Admin only'}, status=status.HTTP_403_FORBIDDEN)
    try:
        order = Order.objects.get(pk=pk)
    except Order.DoesNotExist:
        return Response({'message': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    order.order_status = request.data.get('order_status', order.order_status)
    order.save()
    return Response(OrderSerializer(order).data)
