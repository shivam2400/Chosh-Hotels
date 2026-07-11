"""
Admin views for session and cookie management
"""
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.contrib.sessions.models import Session


@staff_member_required
def admin_session_manager(request):
    """
    Admin session management page with detailed session information
    """
    session_data = dict(request.session.items())
    session_key = request.session.session_key or 'Not set'
    user = request.user if request.user.is_authenticated else None
    
    # Get all active sessions from database
    active_sessions = []
    if user:
        all_sessions = Session.objects.filter(expire_date__gte=timezone.now())
        for session in all_sessions:
            try:
                session_dict = session.get_decoded()
                if 'user_id' in session_dict:
                    active_sessions.append({
                        'session_key': session.session_key,
                        'expire_date': session.expire_date,
                        'user_id': session_dict.get('user_id'),
                    })
            except Exception:
                pass
    
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'clear_all':
            request.session.flush()
            messages.success(request, 'All session data cleared successfully.')
            return redirect('admin:admin_session_manager')
        elif action == 'set_data':
            key = request.POST.get('key', '').strip()
            value = request.POST.get('value', '').strip()
            if key:
                request.session[key] = value
                messages.success(request, f'Session key "{key}" set successfully.')
                return redirect('admin:admin_session_manager')
            else:
                messages.error(request, 'Key is required to set session data.')
        elif action == 'delete_key':
            key = request.POST.get('key', '').strip()
            if key in request.session:
                del request.session[key]
                messages.success(request, f'Session key "{key}" deleted successfully.')
                return redirect('admin:admin_session_manager')
            else:
                messages.error(request, f'Session key "{key}" not found.')
        elif action == 'refresh_session':
            request.session.modified = True
            messages.success(request, 'Session refreshed successfully.')
            return redirect('admin:admin_session_manager')
    
    return render(request, 'admin/tools/session_manager.html', {
        'session_key': session_key,
        'user': user,
        'session_data': session_data,
        'data_count': len(session_data),
        'active_sessions': active_sessions,
        'title': 'Admin Session Manager',
        'has_permission': True,
        'opts': {'app_label': 'hotel'},
    })


@staff_member_required
def admin_cookie_manager(request):
    """
    Admin cookie management page with detailed cookie information
    """
    cookies = request.COOKIES
    user_agent = request.META.get('HTTP_USER_AGENT', 'Unknown')
    cookie_count = len(cookies)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        response = redirect('admin:admin_cookie_manager')
        
        if action == 'set_cookie':
            name = request.POST.get('name', '').strip()
            value = request.POST.get('value', '').strip()
            max_age = int(request.POST.get('max_age', 86400))
            http_only = request.POST.get('http_only') == 'on'
            secure = request.POST.get('secure') == 'on'
            
            if name and value:
                response = redirect('admin:admin_cookie_manager')
                response.set_cookie(
                    name, 
                    value, 
                    max_age=max_age,
                    httponly=http_only,
                    secure=secure,
                    samesite='Lax'
                )
                messages.success(request, f'Cookie "{name}" set successfully.')
                return response
            else:
                messages.error(request, 'Cookie name and value are required.')
        elif action == 'clear_all':
            response = redirect('admin:admin_cookie_manager')
            for cookie_name in list(request.COOKIES.keys()):
                if cookie_name not in ['csrftoken', 'sessionid']:  # Preserve essential cookies
                    response.delete_cookie(cookie_name)
            messages.success(request, 'All non-essential cookies cleared successfully.')
            return response
        elif action == 'set_defaults':
            response = redirect('admin:admin_cookie_manager')
            response.set_cookie('admin_theme', 'light', max_age=86400*30, httponly=True)
            response.set_cookie('admin_language', 'en', max_age=86400*30, httponly=True)
            response.set_cookie('admin_preferences', 'default', max_age=86400*7, httponly=True)
            messages.success(request, 'Default admin cookies set successfully.')
            return response
        elif action == 'delete_cookie':
            cookie_name = request.POST.get('cookie_name', '').strip()
            if cookie_name and cookie_name not in ['csrftoken', 'sessionid']:
                response = redirect('admin:admin_cookie_manager')
                response.delete_cookie(cookie_name)
                messages.success(request, f'Cookie "{cookie_name}" deleted successfully.')
                return response
            else:
                messages.error(request, 'Cannot delete essential cookies (csrftoken, sessionid).')
    
    return render(request, 'admin/tools/cookie_manager.html', {
        'cookies': cookies,
        'user_agent': user_agent,
        'cookie_count': cookie_count,
        'title': 'Admin Cookie Manager',
        'has_permission': True,
        'opts': {'app_label': 'hotel'},
    })


@staff_member_required
def admin_session_info(request):
    """
    AJAX endpoint to get detailed session information
    """
    session_data = {
        'session_key': request.session.session_key or 'Not set',
        'session_data': dict(request.session.items()),
        'expire_date': None,
        'is_authenticated': request.user.is_authenticated,
        'user_id': request.user.id if request.user.is_authenticated else None,
    }
    
    # Try to get expire date from database session
    if session_data['session_key'] != 'Not set':
        try:
            db_session = Session.objects.get(session_key=session_data['session_key'])
            session_data['expire_date'] = db_session.expire_date.isoformat() if db_session.expire_date else None
        except Session.DoesNotExist:
            pass
    
    return JsonResponse(session_data)


@staff_member_required
def admin_cookie_info(request):
    """
    AJAX endpoint to get detailed cookie information
    """
    cookie_data = {
        'cookies': dict(request.COOKIES),
        'cookie_count': len(request.COOKIES),
        'user_agent': request.META.get('HTTP_USER_AGENT', 'Unknown'),
        'csrftoken': request.COOKIES.get('csrftoken', 'Not set'),
        'sessionid': request.COOKIES.get('sessionid', 'Not set'),
    }
    
    return JsonResponse(cookie_data)
