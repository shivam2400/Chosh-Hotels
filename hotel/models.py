
from django.db import models
from django.contrib.auth.models import User

class Hotel(models.Model):
    CITY_CHOICES = [
        ('mumbai', 'Mumbai'),
        ('delhi', 'New Delhi'),
        ('bangalore', 'Bangalore'),
        ('chennai', 'Chennai'),
        ('kolkata', 'Kolkata'),
        ('ahmedabad','Ahmedabad')
    ]
    
    name = models.CharField(max_length=100, default='Chosh Hotel')
    city = models.CharField(max_length=20, choices=CITY_CHOICES)
    address = models.TextField()
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    description = models.TextField()
    total_rooms = models.IntegerField()
    amenities = models.TextField()
    check_in_time = models.TimeField(default='14:00')
    check_out_time = models.TimeField(default='12:00')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} - {self.get_city_display()}"

class Room(models.Model):
    ROOM_TYPES = [
        ('single', 'Single'),
        ('double', 'Double'),
        ('suite', 'Suite'),
        ('deluxe', 'Deluxe'),
    ]
    
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='rooms')
    room_number = models.CharField(max_length=10)
    room_type = models.CharField(max_length=10, choices=ROOM_TYPES)
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    capacity = models.IntegerField()
    is_available = models.BooleanField(default=True)
    image = models.ImageField(upload_to='rooms/', blank=True, null=True)
    
    def __str__(self):
        return f"Room {self.room_number} - {self.hotel.name}"
    
    def is_available_for_dates(self, check_in_date, check_out_date, exclude_booking_id=None):
        """
        Check if room is available for the given date range.
        Returns True if available, False if there are overlapping bookings.
        
        Two date ranges overlap if:
        - new_check_in < existing_check_out AND new_check_out > existing_check_in
        """
        queryset = Booking.objects.filter(room=self)
        
        if exclude_booking_id:
            queryset = queryset.exclude(id=exclude_booking_id)
        
        # Check for overlapping bookings
        # Overlap occurs when the new booking dates intersect with existing booking dates
        overlapping_bookings = queryset.filter(
            check_in_date__lt=check_out_date,
            check_out_date__gt=check_in_date
        )
        
        return not overlapping_bookings.exists()

class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    check_in_date = models.DateField()
    check_out_date = models.DateField()
    guests = models.IntegerField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    booking_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Booking {self.id} - {self.user.username}"
