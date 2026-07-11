from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from django.contrib.sessions.models import Session
from django.contrib.auth.models import User
from .models import Hotel, Room, Booking


def admin_only(view_func):
    """Decorator to restrict access to only shivam24 user"""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'You must be logged in to access this page.')
            return redirect('login')
        
        if request.user.username != 'shivam24':
            messages.error(request, 'Access denied. This page is only accessible to admin.')
            return redirect('home')
        
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
@admin_only
def admin_dashboard(request):
    """Main admin dashboard with all management features"""
    
    # Get all statistics
    total_users = User.objects.count()
    total_hotels = Hotel.objects.count()
    total_rooms = Room.objects.count()
    total_bookings = Booking.objects.count()
    active_bookings = Booking.objects.filter(
        check_out_date__gte=timezone.now().date()
    ).count()
    
    # Get all users (excluding admin)
    all_users = User.objects.exclude(username='shivam24').order_by('-date_joined')
    
    # Get all bookings with user and room details
    all_bookings = Booking.objects.select_related('user', 'room', 'room__hotel').order_by('-booking_date')
    
    # Get all hotels with room counts
    all_hotels = Hotel.objects.prefetch_related('rooms').all().order_by('city')
    hotels_data = []
    for hotel in all_hotels:
        available_rooms = hotel.rooms.filter(is_available=True).count()
        hotels_data.append({
            'hotel': hotel,
            'available_rooms': available_rooms,
        })
    
    # Get session data
    session_data = dict(request.session.items())
    session_key = request.session.session_key or 'Not set'
    
    # Get all active sessions
    active_sessions = []
    all_sessions = Session.objects.filter(expire_date__gte=timezone.now())
    for session in all_sessions:
        try:
            session_dict = session.get_decoded()
            if 'user_id' in session_dict:
                user_id = session_dict.get('user_id')
                try:
                    user = User.objects.get(id=user_id)
                    active_sessions.append({
                        'session_key': session.session_key,
                        'expire_date': session.expire_date,
                        'user': user,
                        'user_id': user_id,
                    })
                except User.DoesNotExist:
                    pass
        except Exception:
            pass
    
    # Get cookies
    cookies = request.COOKIES
    
    # Handle POST requests for cookie and session management
    if request.method == 'POST':
        action = request.POST.get('action')
        
        # Cookie management
        if action == 'set_cookie':
            name = request.POST.get('cookie_name', '').strip()
            value = request.POST.get('cookie_value', '').strip()
            max_age = int(request.POST.get('cookie_max_age', 86400))
            
            if name and value:
                response = redirect('admin_dashboard')
                response.set_cookie(name, value, max_age=max_age, httponly=True)
                messages.success(request, f'Cookie "{name}" set successfully.')
                return response
            else:
                messages.error(request, 'Cookie name and value are required.')
        
        elif action == 'delete_cookie':
            cookie_name = request.POST.get('cookie_name', '').strip()
            if cookie_name and cookie_name not in ['csrftoken', 'sessionid']:
                response = redirect('admin_dashboard')
                response.delete_cookie(cookie_name)
                messages.success(request, f'Cookie "{cookie_name}" deleted successfully.')
                return response
            else:
                messages.error(request, 'Cannot delete essential cookies.')
        
        elif action == 'clear_all_cookies':
            response = redirect('admin_dashboard')
            for cookie_name in list(request.COOKIES.keys()):
                if cookie_name not in ['csrftoken', 'sessionid']:
                    response.delete_cookie(cookie_name)
            messages.success(request, 'All non-essential cookies cleared.')
            return response
        
        # Session management
        elif action == 'set_session':
            key = request.POST.get('session_key', '').strip()
            value = request.POST.get('session_value', '').strip()
            if key:
                request.session[key] = value
                request.session.modified = True
                messages.success(request, f'Session key "{key}" set successfully.')
                return redirect('admin_dashboard')
            else:
                messages.error(request, 'Session key is required.')
        
        elif action == 'delete_session_key':
            key = request.POST.get('session_key', '').strip()
            if key in request.session:
                del request.session[key]
                request.session.modified = True
                messages.success(request, f'Session key "{key}" deleted successfully.')
                return redirect('admin_dashboard')
            else:
                messages.error(request, f'Session key "{key}" not found.')
        
        elif action == 'clear_all_sessions':
            request.session.flush()
            messages.success(request, 'All session data cleared.')
            return redirect('admin_dashboard')
    
    context = {
        'total_users': total_users,
        'total_hotels': total_hotels,
        'total_rooms': total_rooms,
        'total_bookings': total_bookings,
        'active_bookings': active_bookings,
        'all_users': all_users,
        'all_bookings': all_bookings,
        'all_hotels': all_hotels,
        'hotels_data': hotels_data,
        'session_data': session_data,
        'session_key': session_key,
        'active_sessions': active_sessions,
        'cookies': cookies,
        'cookie_count': len(cookies),
    }
    
    return render(request, 'hotel/admin_dashboard.html', context)

