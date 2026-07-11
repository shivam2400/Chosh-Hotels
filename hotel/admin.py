
from django.contrib import admin
from django.core.exceptions import ValidationError
from django import forms
from .models import Hotel, Room, Booking

# Customize Admin Site
admin.site.site_header = "Chosh Hotel Administration"
admin.site.site_title = "Chosh Hotel Admin"
admin.site.index_title = "Welcome to Chosh Hotel Admin Panel"

@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'total_rooms', 'phone']
    list_filter = ['city']
    search_fields = ['name', 'city']

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['room_number', 'hotel', 'room_type', 'price_per_night', 'is_available']
    list_filter = ['hotel', 'room_type', 'is_available']

class BookingAdminForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = '__all__'
    
    def clean(self):
        cleaned_data = super().clean()
        check_in_date = cleaned_data.get('check_in_date')
        check_out_date = cleaned_data.get('check_out_date')
        room = cleaned_data.get('room')
        guests = cleaned_data.get('guests', 1)
        booking_id = self.instance.pk if self.instance else None
        
        if check_in_date and check_out_date and room:
            # Check if check-out is after check-in
            if check_out_date <= check_in_date:
                raise ValidationError({
                    'check_out_date': 'Check-out date must be after check-in date.'
                })
            
            # Check if room is available for the requested dates
            if not room.is_available_for_dates(check_in_date, check_out_date, exclude_booking_id=booking_id):
                raise ValidationError({
                    'room': f'Room {room.room_number} is already booked for the selected dates. Please choose different dates.'
                })
            
            # Calculate total amount including extra guest charges
            days = (check_out_date - check_in_date).days
            base_amount = days * room.price_per_night
            
            # Add extra guest charge if guests exceed capacity
            if guests > room.capacity:
                extra_guests = guests - room.capacity
                extra_charge = extra_guests * 500 * days  # 500 per person per day
                total_amount = base_amount + extra_charge
            else:
                total_amount = base_amount
            
            # Update total_amount in cleaned_data
            cleaned_data['total_amount'] = total_amount
        
        return cleaned_data

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    form = BookingAdminForm
    list_display = ['id', 'user', 'room', 'check_in_date', 'check_out_date', 'booking_date']
    list_filter = ['booking_date']
