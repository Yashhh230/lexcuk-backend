from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['product_id', 'name', 'image', 'size', 'price', 'qty']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    user_email = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = '__all__'

    def get_user_email(self, obj):
        return obj.user.email if obj.user else obj.guest_email


class CreateOrderSerializer(serializers.Serializer):
    items = OrderItemSerializer(many=True)
    shipping_name = serializers.CharField()
    shipping_phone = serializers.CharField()
    shipping_line1 = serializers.CharField()
    shipping_line2 = serializers.CharField(required=False, default='')
    shipping_city = serializers.CharField()
    shipping_state = serializers.CharField()
    shipping_pincode = serializers.CharField()
    payment_method = serializers.ChoiceField(choices=['razorpay', 'cod'])
    guest_email = serializers.EmailField(required=False, default='')
