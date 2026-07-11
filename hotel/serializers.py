from rest_framework import serializers
from .models import Hotel, Room, Booking

class HotelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hotel
        fields = ['id', 'name', 'city', 'address', 'phone', 'email', 'description', 'total_rooms', 'amenities']

class RoomSerializer(serializers.ModelSerializer):
    hotel = serializers.PrimaryKeyRelatedField(read_only=True)
    class Meta:
        model = Room
        fields = ['id', 'hotel', 'room_number', 'room_type', 'price_per_night', 'capacity', 'is_available']

class BookingSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    class Meta:
        model = Booking
        fields = ['id', 'user', 'room', 'check_in_date', 'check_out_date', 'guests', 'total_amount', 'booking_date']
        read_only_fields = ['total_amount', 'booking_date']

