# checkin_views.py
# InSync — Django endpoints consumed by qr_screens.dart
#
# ENDPOINTS:
#   POST /api/register/              → create Registration, return QR hash
#   POST /api/checkin/               → toggle is_checked_in, return result
#   GET  /api/events/<id>/stats/     → checked_in_count + total_capacity
#
# SETUP:
#   1. Add to urls.py:
#        from .checkin_views import register_for_event, check_in, event_stats
#        urlpatterns += [
#            path('api/register/',             register_for_event),
#            path('api/checkin/',              check_in),
#            path('api/events/<int:event_id>/stats/', event_stats),
#        ]
#
#   2. Ensure your models.py matches (or extend what you have):
#        see models section at the bottom of this file.
#
#   3. settings.py — CORS for PythonAnywhere:
#        INSTALLED_APPS += ['corsheaders']
#        MIDDLEWARE = ['corsheaders.middleware.CorsMiddleware', ...rest...]
#        CORS_ALLOWED_ORIGINS = [
#            'https://your-flutter-build-host.web.app',
#            'http://localhost:*',          # dev
#        ]
#        # OR during demo week, permissive (revert after):
#        CORS_ALLOW_ALL_ORIGINS = True

"""
from django.db import models

class Event(models.Model):
    title          = models.CharField(max_length=255)
    organizer_club = models.CharField(max_length=255, blank=True)
    date_time      = models.DateTimeField()
    location_text  = models.CharField(max_length=255, blank=True)
    description    = models.TextField(blank=True)
    total_capacity = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return self.title


class Registration(models.Model):
    event          = models.ForeignKey(Event, on_delete=models.CASCADE,
                                       related_name='registrations')
    student_id     = models.CharField(max_length=50)
    email          = models.EmailField()
    qr_hash_token  = models.CharField(max_length=64, unique=True, db_index=True)
    is_checked_in  = models.BooleanField(default=False)
    registered_at  = models.DateTimeField(auto_now_add=True)
    # Optional — add for audit trail:
    # checked_in_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        # Prevent a student registering for the same event twice
        unique_together = [('event', 'student_id')]

    def __str__(self):
        return f'{self.student_id} → {self.event.title}'
"""

import hashlib
import os
import json
import datetime

from django.http       import JsonResponse
from django.views.decorators.csrf  import csrf_exempt
from django.views.decorators.http  import require_http_methods
from django.utils      import timezone

# Adjust import path to match your app structure
from .models import Event, Registration, EventFeedback

# ─── HELPERS ──────────────────────────────────────────────────────────────────

def _json_body(request) -> dict:
    """Safely parse JSON request body; return empty dict on failure."""
    try:
        return json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}


def _generate_token(student_id, email, event_id):
    """
    SHA-256 token — unique per student+event combination.
    Change INSYNC_SALT in your environment before going live.
    """
    salt = os.environ.get('INSYNC_SALT', 'dev-salt-change-in-prod')
    raw  = f'{student_id}:{email}:{event_id}:{salt}'
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


# ─── VIEW 1 — REGISTER & GENERATE QR TOKEN ────────────────────────────────────

@csrf_exempt
@require_http_methods(['POST', 'OPTIONS'])
def register_for_event(request):
    """
    POST /api/register/
    Body: { "student_id": "HS220145", "email": "s@school.edu", "event_id": 3 }

    Returns:
        200: { "success": true, "token": "<sha256hex>",
                "event_title": "...", "event_date": "..." }
        400: { "success": false, "message": "..." }
        409: { "success": false, "message": "Already registered",
               "token": "<existing token>" }   ← safe to re-display QR
        { success:false, token, event_title, event_date, message }
    """
    if request.method == 'OPTIONS':
        return JsonResponse({}, status=200)

    data       = _json_body(request)
    student_id = data.get('student_id', '').strip()
    email      = data.get('email', '').strip().lower()
    event_id   = data.get('event_id')

    # ── Validation ──────────────────────────────────────────────────────────
    if not student_id or not email or not event_id:
        return JsonResponse(
            {'success': False, 'message': 'student_id, email, and event_id are required'},
            status=400,
        )

    try:
        event = Event.objects.get(pk=event_id)
    except Event.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Event not found'}, status=400)

    # ── Duplicate check ──────────────────────────────────────────────────────
    existing = Registration.objects.filter(event=event, student_id=student_id).first()
    if existing:
        # 1. Generate the combined date/time string right before building the response
        start_str = event.start_time.strftime('%a %d %b · %H:%M')
        if getattr(event, 'end_time', None):
            end_str = event.end_time.strftime('%H:%M')
            display_date = f"{start_str} - {end_str}"
        else:
            display_date = start_str #use for 'event_date'
        return JsonResponse({
            'success': False,
            'message': 'Already registered',
            'token': existing.qr_hash_token,           # return existing token so Flutter
            'event_title': event.title,                #   can re-render the QR code    
            'event_date': display_date,
        }, status=409)

    # ── Capacity check ───────────────────────────────────────────────────────
    """
    if event.total_capacity and event.total_capacity > 0:
        current_count = Registration.objects.filter(event=event).count()
        if current_count >= event.total_capacity:
            return JsonResponse(
                {'success': False, 'message': 'Event is at full capacity'},
                status=400,
            )
    """
    # ── Create registration ──────────────────────────────────────────────────
    token = _generate_token(student_id, email, event_id)
    reg   = Registration.objects.create(
        event          = event,
        student_id     = student_id,
        email          = email,
        qr_hash_token  = token,
        is_checked_in  = False,
    )

    return JsonResponse({
        'success':     True,
        'token':       reg.qr_hash_token,
        'event_title': event.title,
        'event_date':  event.start_time.strftime('%a %d %b · %H:%M'), #start_time now here
    })


# ─── VIEW 2 — CHECK-IN (Soat Vé) ──────────────────────────────────────────────

@csrf_exempt
@require_http_methods(['POST', 'OPTIONS'])
def check_in(request):
    """
    POST /api/checkin/
    Body: { "token": "<sha256hex>", "event_id": 3 }

    Returns:
        200 success:  { "success": true,  "message": "Checked in",
                         "student_id": "HS220145", "email": "s@school.edu" }
        200 duplicate:{ "success": false, "message": "Already checked in",
                         "student_id": "HS220145" }
        404:          { "success": false, "message": "Token not found" }
    """
    if request.method == 'OPTIONS':
        return JsonResponse({}, status=200)

    data     = _json_body(request)
    token    = data.get('token', '').strip()
    event_id = data.get('event_id')

    if not token:
        return JsonResponse({'success': False, 'message': 'Token is required'}, status=400)

    try:
        reg = Registration.objects.select_related('event').get(
            qr_hash_token=token,
            event_id=event_id,
        )
    except Registration.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Token not found — invalid ticket'}, status=404)

    if reg.is_checked_in:
        return JsonResponse({
            'success':    False,
            'message':    'Already checked in',
            'student_id': reg.student_id,
            'email':      reg.email,
        })

    # Toggle → True
    reg.is_checked_in    = True
    # reg.checked_in_at    = timezone.now()   # optional timestamp field — add to model if desired
    reg.save(update_fields=['is_checked_in']) # this already does the above correctly

    return JsonResponse({
        'success':    True,
        'message':    'Checked in',
        'student_id': reg.student_id,
        'email':      reg.email,
    })


# ─── VIEW 3 — EVENT STATS (live counter) ──────────────────────────────────────

@require_http_methods(['GET', 'OPTIONS'])
def event_stats(request, event_id: int):
    """
    GET /api/events/<event_id>/stats/

    Returns:
        200: { "checked_in_count": 42, "total_capacity": 200,
               "registered_count": 180 }
        404: { "message": "Event not found" }
    """
    try:
        event = Event.objects.get(pk=event_id)
    except Event.DoesNotExist:
        return JsonResponse({'message': 'Event not found'}, status=404)

    qs = Registration.objects.filter(event=event)
    return JsonResponse({
        'checked_in_count':  qs.filter(is_checked_in=True).count(),
        'registered_count':  qs.count(),
        'total_capacity':    0, #event.total_capacity or 0
    })


# ─── MODELS REFERENCE ─────────────────────────────────────────────────────────
# Paste into models.py if not already present.
# (Import and run: python manage.py makemigrations && python manage.py migrate)

# ─── VIEW 4 — SUBMIT EVENT FEEDBACK ──────────────────────────────────────────

@csrf_exempt
@require_http_methods(['POST', 'OPTIONS'])
def submit_event_feedback(request, event_id): # Ép nhận event_id từ URL
    if request.method == 'OPTIONS':
        return JsonResponse({}, status=200)

    data        = _json_body(request)
    student_id  = str(data.get('student_id', '')).strip()
    star_rating = data.get('star_rating')
    comment     = str(data.get('comment', '')).strip()

    if not student_id or star_rating is None:
        return JsonResponse(
            {'success': False, 'message': 'student_id and star_rating are required'},
            status=400,
        )

    if not isinstance(star_rating, int) or not (1 <= star_rating <= 5):
        return JsonResponse(
            {'success': False, 'message': 'star_rating must be 1–5'},
            status=400,
        )

    try:
        event = Event.objects.get(pk=event_id)
    except Event.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Event not found'}, status=404) # Sửa thành 404

    if EventFeedback.objects.filter(event=event, student_id=student_id).exists():
        return JsonResponse(
            {'success': False, 'message': 'You have already submitted feedback for this event'},
            status=409,
        )

    EventFeedback.objects.create(
        event=event, student_id=student_id,
        star_rating=star_rating, comment=comment,
    )
    return JsonResponse({'success': True, 'message': 'Feedback submitted. Thank you!'})


@csrf_exempt
@require_http_methods(['GET','OPTIONS'])
def get_event_feedback(request, event_id):
    student_id = request.GET.get('student_id', '').strip()
    if not student_id:
        return JsonResponse({'exists': False})
        
    try:
        fb = EventFeedback.objects.get(event_id=event_id, student_id=student_id)
        return JsonResponse({
            'exists': True,
            'star_rating': fb.star_rating,
            'comment': fb.comment,
        })
    except EventFeedback.DoesNotExist:
        return JsonResponse({'exists': False})


@csrf_exempt  
@require_http_methods(['PATCH', 'OPTIONS']) # Thêm OPTIONS để Flutter Web không dính lỗi CORS
def update_event_feedback_comment(request, event_id):
    if request.method == 'OPTIONS':
        return JsonResponse({}, status=200)

    data       = _json_body(request)
    student_id = str(data.get('student_id', '')).strip()
    comment    = str(data.get('comment', '')).strip()
    
    try:
        fb = EventFeedback.objects.get(event_id=event_id, student_id=student_id)
        fb.comment = comment
        fb.save()
        return JsonResponse({'success': True, 'message': 'Nhận xét đã được cập nhật'})
    except EventFeedback.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Không tìm thấy feedback'}, status=404)