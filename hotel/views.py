
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Hotel, Room, Booking
from .forms import BookingForm
from django.http import HttpResponse, JsonResponse
from rest_framework import viewsets, permissions
from .serializers import HotelSerializer, RoomSerializer, BookingSerializer

def home(request):
    hotels = Hotel.objects.all()
    cities = Hotel.CITY_CHOICES
    return render(request, 'hotel/home.html', {'hotels': hotels, 'cities': cities})

def hotel_list(request):
    city = request.GET.get('city')
    hotels = Hotel.objects.all()
    if city:
        hotels = hotels.filter(city=city)
    return render(request, 'hotel/hotels.html', {
        'hotels': hotels, 'selected_city': city, 'cities': Hotel.CITY_CHOICES
    })

def hotel_detail(request, hotel_id):
    hotel = get_object_or_404(Hotel, id=hotel_id)
    rooms = hotel.rooms.filter(is_available=True)
    
    # Filter by room type if provided
    room_type = request.GET.get('room_type')
    if room_type:
        rooms = rooms.filter(room_type=room_type)
    
    return render(request, 'hotel/hotel_detail.html', {
        'hotel': hotel, 
        'rooms': rooms,
        'selected_room_type': room_type,
        'room_types': Room.ROOM_TYPES
    })

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully!')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def book_room(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    
    if request.method == 'POST':
        # Check if this is a confirmation for extra guests
        if 'confirm_extra_guests' in request.POST:
            # Retrieve booking data from session
            booking_data = request.session.get('pending_booking', {})
            # Compare room_id as string since we store it as string
            if not booking_data or str(booking_data.get('room_id')) != str(room_id):
                messages.error(request, 'Booking session expired. Please try again.')
                return redirect('hotel_detail', hotel_id=room.hotel.id)
            
            # Parse dates from ISO format
            from datetime import date
            check_in_date = date.fromisoformat(booking_data['check_in_date'])
            check_out_date = date.fromisoformat(booking_data['check_out_date'])
            
            # Create the booking with extra guest charge
            booking = Booking(
                user=request.user,
                room=room,
                check_in_date=check_in_date,
                check_out_date=check_out_date,
                guests=booking_data['guests'],
                total_amount=booking_data['total_amount']
            )
            booking.save()
            
            # Clear session data
            if 'pending_booking' in request.session:
                del request.session['pending_booking']
                request.session.modified = True
            
            # Redirect to booking confirmation page
            return redirect('booking_confirmation', booking_id=booking.id)
        
        # Regular form submission
        form = BookingForm(request.POST, room=room)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.room = room
            
            # Validate date range
            if booking.check_in_date >= booking.check_out_date:
                messages.error(request, 'Check-out date must be after check-in date.')
                guest_limits = {
                    'single': 2,
                    'double': 4,
                    'deluxe': 3,
                    'suite': 3,
                }
                max_guests = guest_limits.get(room.room_type, 10)
                return render(request, 'hotel/book_room.html', {
                    'room': room, 
                    'form': form,
                    'max_guests': max_guests
                })
            
            # Check if room is available for the requested dates
            if not room.is_available_for_dates(booking.check_in_date, booking.check_out_date):
                messages.error(
                    request, 
                    f'Room {room.room_number} is already booked for the selected dates. Please choose different dates.'
                )
                guest_limits = {
                    'single': 2,
                    'double': 4,
                    'deluxe': 3,
                    'suite': 3,
                }
                max_guests = guest_limits.get(room.room_type, 10)
                return render(request, 'hotel/book_room.html', {
                    'room': room, 
                    'form': form,
                    'max_guests': max_guests
                })
            
            days = (booking.check_out_date - booking.check_in_date).days
            base_amount = days * room.price_per_night
            
            # Check if guests exceed room capacity
            if booking.guests > room.capacity:
                extra_guests = booking.guests - room.capacity
                extra_charge = extra_guests * 500 * days  # 500 per person per day
                total_amount = base_amount + extra_charge
                
                # Store booking data in session for confirmation
                request.session['pending_booking'] = {
                    'room_id': str(room_id),  # Convert to string for consistency
                    'check_in_date': booking.check_in_date.isoformat(),
                    'check_out_date': booking.check_out_date.isoformat(),
                    'guests': booking.guests,
                    'base_amount': float(base_amount),
                    'extra_guests': extra_guests,
                    'extra_charge': float(extra_charge),
                    'total_amount': float(total_amount)
                }
                request.session.modified = True  # Ensure session is saved
                
                # Show confirmation page
                return render(request, 'hotel/confirm_extra_guests.html', {
                    'room': room,
                    'booking': booking,
                    'base_amount': base_amount,
                    'extra_guests': extra_guests,
                    'extra_charge': extra_charge,
                    'total_amount': total_amount,
                    'days': days
                })
            else:
                # No extra guests, proceed with normal booking
                booking.total_amount = base_amount
                booking.save()
                # Redirect to booking confirmation page
                return redirect('booking_confirmation', booking_id=booking.id)
    else:
        # Clear any pending booking session when accessing the booking page via GET
        if 'pending_booking' in request.session:
            del request.session['pending_booking']
            request.session.modified = True
        
        # Get max guests limit for this room type
        guest_limits = {
            'single': 2,
            'double': 4,
            'deluxe': 3,
            'suite': 3,
        }
        max_guests = guest_limits.get(room.room_type, 10)
        
        form = BookingForm(room=room)
        return render(request, 'hotel/book_room.html', {
            'room': room, 
            'form': form,
            'max_guests': max_guests
        })

@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-booking_date')
    return render(request, 'hotel/my_bookings.html', {'bookings': bookings})

@login_required
def booking_confirmation(request, booking_id):
    """Display booking confirmation page after successful booking"""
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    # Calculate pricing breakdown
    days = (booking.check_out_date - booking.check_in_date).days
    price_per_night = booking.room.price_per_night
    base_amount = days * price_per_night
    extra_charge = 0
    extra_guests = 0
    
    if booking.guests > booking.room.capacity:
        extra_guests = booking.guests - booking.room.capacity
        extra_charge = extra_guests * 500 * days  # 500 per person per day
    
    return render(request, 'hotel/booking_confirmation.html', {
        'booking': booking,
        'price_per_night': price_per_night,
        'base_amount': base_amount,
        'extra_guests': extra_guests,
        'extra_charge': extra_charge,
        'nights': days
    })

# Cookie utilities
def set_demo_cookie(request):
    response = HttpResponse('Cookie set')
    # Set a simple demo cookie
    response.set_cookie('demo_cookie', 'hello', max_age=60*60*24, httponly=True)
    return response

def get_demo_cookie(request):
    value = request.COOKIES.get('demo_cookie', 'not-set')
    return HttpResponse(f'demo_cookie={value}')

def delete_demo_cookie(request):
    response = HttpResponse('Cookie deleted')
    response.delete_cookie('demo_cookie')
    return response

# Session utilities
def set_demo_session(request):
    request.session['demo_key'] = 'stored'
    return HttpResponse('Session value set')

def get_demo_session(request):
    value = request.session.get('demo_key', 'not-set')
    return HttpResponse(f'demo_key={value}')

def delete_demo_session(request):
    if 'demo_key' in request.session:
        del request.session['demo_key']
    return HttpResponse('Session value deleted')

# REST API viewsets
class HotelViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Hotel.objects.all()
    serializer_class = HotelSerializer
    permission_classes = [permissions.AllowAny]

class RoomViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Room.objects.filter(is_available=True)
    serializer_class = RoomSerializer
    permission_classes = [permissions.AllowAny]

class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).order_by('-booking_date')

    def perform_create(self, serializer):
        room = Room.objects.get(pk=self.request.data.get('room'))
        check_in_date = serializer.validated_data['check_in_date']
        check_out_date = serializer.validated_data['check_out_date']
        guests = serializer.validated_data.get('guests', 1)
        
        # Validate date range
        if check_in_date >= check_out_date:
            from rest_framework.exceptions import ValidationError
            raise ValidationError({'error': 'Check-out date must be after check-in date.'})
        
        # Check if room is available for the requested dates
        if not room.is_available_for_dates(check_in_date, check_out_date):
            from rest_framework.exceptions import ValidationError
            raise ValidationError({
                'error': f'Room {room.room_number} is already booked for the selected dates. Please choose different dates.'
            })
        
        days = (check_out_date - check_in_date).days
        base_amount = days * room.price_per_night
        
        # Calculate extra guest charge if guests exceed capacity
        if guests > room.capacity:
            extra_guests = guests - room.capacity
            extra_charge = extra_guests * 500 * days  # 500 per person per day
            total_amount = base_amount + extra_charge
        else:
            total_amount = base_amount
        
        serializer.save(user=self.request.user, total_amount=total_amount)

def cookie_page(request):
    if request.method == 'POST':
        name = (request.POST.get('name') or '').strip()
        value = (request.POST.get('value') or '').strip()
        max_age_raw = (request.POST.get('max_age') or '').strip()
        max_age = int(max_age_raw) if max_age_raw.isdigit() else None
        message = None
        response = render(request, 'hotel/cookies.html', {
            'cookies': request.COOKIES,
            'message': 'Cookie set' if name and value else 'Name and value are required'
        })
        if name and value:
            response.set_cookie(name, value, max_age=max_age, httponly=True)
        return response
    return render(request, 'hotel/cookies.html', {
        'cookies': request.COOKIES
    })

def session_page(request):
    message = None
    if request.method == 'POST':
        action = request.POST.get('action')
        key = (request.POST.get('key') or '').strip() or 'demo_key'
        value = (request.POST.get('value') or '').strip() or 'stored'
        if action == 'set':
            request.session[key] = value
            message = f'Session {key} set'
        elif action == 'get':
            got = request.session.get(key, 'not-set')
            message = f'{key}={got}'
        elif action == 'delete':
            if key in request.session:
                del request.session[key]
            message = f'Session {key} deleted'
    return render(request, 'hotel/session.html', {
        'session_items': dict(request.session.items()),
        'message': message
    })

def session_manager(request):
    """Advanced session manager with info cards and actions"""
    session_data = dict(request.session.items())
    session_key = request.session.session_key or 'Not set'
    user = request.user if request.user.is_authenticated else None
    
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'clear_all':
            request.session.flush()
            return redirect('session_manager')
        elif action == 'set_data':
            key = request.POST.get('key', '').strip()
            value = request.POST.get('value', '').strip()
            if key:
                request.session[key] = value
        elif action == 'delete_key':
            key = request.POST.get('key', '').strip()
            if key in request.session:
                del request.session[key]
    
    return render(request, 'hotel/session_manager.html', {
        'session_key': session_key,
        'user': user,
        'session_data': session_data,
        'data_count': len(session_data)
    })

def cookie_manager(request):
    """Advanced cookie manager with testing features"""
    cookies = request.COOKIES
    user_agent = request.META.get('HTTP_USER_AGENT', 'Unknown')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'set_cookie':
            name = request.POST.get('name', '').strip()
            value = request.POST.get('value', '').strip()
            max_age = int(request.POST.get('max_age', 86400))
            response = render(request, 'hotel/cookie_manager.html', {
                'cookies': request.COOKIES,
                'user_agent': user_agent,
                'message': f'Cookie {name} set successfully'
            })
            if name and value:
                response.set_cookie(name, value, max_age=max_age, httponly=True)
            return response
        elif action == 'clear_all':
            response = render(request, 'hotel/cookie_manager.html', {
                'cookies': {},
                'user_agent': user_agent,
                'message': 'All cookies cleared'
            })
            for cookie_name in list(request.COOKIES.keys()):
                response.delete_cookie(cookie_name)
            return response
        elif action == 'set_defaults':
            response = render(request, 'hotel/cookie_manager.html', {
                'cookies': request.COOKIES,
                'user_agent': user_agent,
                'message': 'Default cookies set'
            })
            response.set_cookie('theme', 'light', max_age=86400*30)
            response.set_cookie('language', 'en', max_age=86400*30)
            response.set_cookie('preferences', 'default', max_age=86400*7)
            return response
        elif action == 'delete_cookie':
            cookie_name = request.POST.get('cookie_name', '').strip()
            response = render(request, 'hotel/cookie_manager.html', {
                'cookies': request.COOKIES,
                'user_agent': user_agent,
                'message': f'Cookie {cookie_name} deleted'
            })
            if cookie_name:
                response.delete_cookie(cookie_name)
            return response
    
    return render(request, 'hotel/cookie_manager.html', {
        'cookies': cookies,
        'user_agent': user_agent
    })
