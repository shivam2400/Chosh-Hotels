
from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Booking

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['check_in_date', 'check_out_date', 'guests']
        widgets = {
            'check_in_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'check_out_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'guests': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
        }
    
    def __init__(self, *args, **kwargs):
        room = kwargs.pop('room', None)
        super().__init__(*args, **kwargs)
        
        if room:
            # Set max guests limit based on room type
            guest_limits = {
                'single': 2,
                'double': 4,
                'deluxe': 3,
                'suite': 3,
            }
            max_guests = guest_limits.get(room.room_type, 10)
            
            # Update the guests field widget with max attribute
            self.fields['guests'].widget.attrs['max'] = max_guests
            self.fields['guests'].widget.attrs['min'] = 1
            self.max_guests = max_guests
            self.room = room
    
    def clean_guests(self):
        guests = self.cleaned_data.get('guests')
        
        if hasattr(self, 'room') and self.room:
            # Get max guests limit based on room type
            guest_limits = {
                'single': 2,
                'double': 4,
                'deluxe': 3,
                'suite': 3,
            }
            max_guests = guest_limits.get(self.room.room_type, 10)
            
            if guests and guests > max_guests:
                raise ValidationError(
                    f'Maximum {max_guests} guest(s) allowed for {self.room.get_room_type_display()} rooms.'
                )
        
        if guests and guests < 1:
            raise ValidationError('At least 1 guest is required.')
        
        return guests
    
    def clean(self):
        cleaned_data = super().clean()
        check_in_date = cleaned_data.get('check_in_date')
        check_out_date = cleaned_data.get('check_out_date')
        
        if check_in_date and check_out_date:
            # Check if check-out is after check-in
            if check_out_date <= check_in_date:
                raise ValidationError({
                    'check_out_date': 'Check-out date must be after check-in date.'
                })
            
            # Check if check-in is not in the past
            today = timezone.now().date()
            if check_in_date < today:
                raise ValidationError({
                    'check_in_date': 'Check-in date cannot be in the past.'
                })
        
        return cleaned_data
