import json
import datetime

from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import DailyMeal, MealFeedback
from .serializers import DailyMealSerializer


def _json_body(request):
    try:
        return json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}


# ─── VIEW 1 — TODAY'S MEALS ───────────────────────────────────────────────────

@require_http_methods(['GET'])
def meals_today(request):
    today = timezone.localdate()
    meal_type = request.GET.get('type', 'lunch')
    meals = DailyMeal.objects.prefetch_related('feedbacks').filter(
        date=today, meal_type=meal_type, is_active=True
    )
    # Fallback: if nothing is posted for today, show the most recent menu date
    if not meals.exists():
        latest_meal = (
            DailyMeal.objects.filter(meal_type=meal_type, is_active=True)
            .order_by('-date')
            .first()
        )
        if latest_meal:
            meals = DailyMeal.objects.prefetch_related('feedbacks').filter(
                date=latest_meal.date, meal_type=meal_type, is_active=True
            )
    serializer = DailyMealSerializer(meals, many=True)
    return JsonResponse({'meals': serializer.data})


# ─── VIEW 2 — SINGLE MEAL (for QR deep link) ─────────────────────────────────

@require_http_methods(['GET'])
def meal_detail(request, meal_id):
    try:
        meal = DailyMeal.objects.prefetch_related('feedbacks').get(
            pk=meal_id, is_active=True
        )
    except DailyMeal.DoesNotExist:
        return JsonResponse({'message': 'Meal not found'}, status=404)
    serializer = DailyMealSerializer(meal)
    return JsonResponse(serializer.data)


# ─── VIEW 3 — SUBMIT MEAL FEEDBACK ───────────────────────────────────────────

@csrf_exempt
@require_http_methods(['POST', 'OPTIONS'])
def submit_meal_feedback(request):
    if request.method == 'OPTIONS':
        return JsonResponse({}, status=200)

    data            = _json_body(request)
    meal_id         = data.get('meal_id')
    overall_stars   = data.get('overall_stars')
    component_votes = data.get('component_votes', {})
    selected_tags   = data.get('selected_tags', [])
    service_issue   = str(data.get('service_issue', '')).strip()

    if not meal_id or not overall_stars:
        return JsonResponse(
            {'success': False, 'message': 'meal_id and overall_stars are required'},
            status=400,
        )

    if not isinstance(overall_stars, int) or not (1 <= overall_stars <= 5):
        return JsonResponse(
            {'success': False, 'message': 'overall_stars must be 1–5'},
            status=400,
        )

    try:
        meal = DailyMeal.objects.get(pk=meal_id, is_active=True)
    except DailyMeal.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Meal not found'}, status=404)

    MealFeedback.objects.create(
        daily_meal      = meal,
        overall_stars   = overall_stars,
        component_votes = component_votes,
        selected_tags   = selected_tags,
        service_issue   = service_issue,
    )

    feedbacks = meal.feedbacks.all()
    new_avg   = round(sum(f.overall_stars for f in feedbacks) / feedbacks.count(), 1)

    return JsonResponse({
        'success':      True,
        'new_average':  new_avg,
        'rating_count': feedbacks.count(),
    })