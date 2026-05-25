"""
URL configuration for club_announce_app_backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from events.views import ClubViewSet, EventViewSet, AnnouncementViewSet
from events.checkin_views import (
    register_for_event,
    check_in,
    event_stats,
    submit_event_feedback,
    get_event_feedback,
    update_event_feedback_comment,
)
from events.canteen_views import (
    meals_today,
    meal_detail,
    submit_meal_feedback,
)

router = DefaultRouter()
router.register(r'clubs', ClubViewSet)
router.register(r'events', EventViewSet)
router.register(r'announcements', AnnouncementViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/register/',                        register_for_event),
    path('api/checkin/',                         check_in),
    path('api/events/<int:event_id>/stats/',     event_stats),
    path('api/events/<int:event_id>/feedback/', get_event_feedback),       # GET
    path('api/events/<int:event_id>/feedback/update/', update_event_feedback_comment),  # PATCH
    path('api/events/<int:event_id>/feedback/',  submit_event_feedback),
    path('api/meals/today/',                     meals_today),
    path('api/meals/<int:meal_id>/',             meal_detail),
    path('api/meals/feedback/',                  submit_meal_feedback),
]
# no website for 127.0.0.1:8000 only 127.0.0.1:8000/admin/ or 127.0.0.1:8000/api/