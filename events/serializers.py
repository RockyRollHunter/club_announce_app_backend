from rest_framework import serializers
from .models import (Club, Event, Announcement, Registration,
                     DailyMeal, ComponentTag, MealFeedback, EventFeedback)


class ClubSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Club
        fields = '__all__'


class EventSerializer(serializers.ModelSerializer):
    club = ClubSerializer(read_only=True)
    class Meta:
        model  = Event
        fields = '__all__'


class AnnouncementSerializer(serializers.ModelSerializer):
    club = ClubSerializer(read_only=True)
    class Meta:
        model  = Announcement
        fields = '__all__'


class RegistrationSerializer(serializers.ModelSerializer):
    class Meta:
        model        = Registration
        fields       = ['id', 'event', 'student_id', 'email',
                        'qr_hash_token', 'is_checked_in', 'registered_at']
        read_only_fields = ['qr_hash_token', 'is_checked_in', 'registered_at']


class ComponentTagSerializer(serializers.ModelSerializer):
    class Meta:
        model  = ComponentTag
        fields = ['id', 'component', 'label', 'is_default']


class DailyMealSerializer(serializers.ModelSerializer):
    average_rating = serializers.SerializerMethodField()
    rating_count   = serializers.SerializerMethodField()
    # Tags grouped by component — sent to Flutter so it knows which tags to show
    tags_by_component = serializers.SerializerMethodField()

    class Meta:
        model  = DailyMeal
        fields = ['id', 'date', 'meal_type', 'set_number', 'photo_url',
                  'components', 'is_active', 'average_rating',
                  'rating_count', 'tags_by_component']

    def get_average_rating(self, obj):
        feedbacks = obj.feedbacks.all()
        if not feedbacks.exists():
            return None
        return round(sum(f.overall_stars for f in feedbacks) / feedbacks.count(), 1)

    def get_rating_count(self, obj):
        return obj.feedbacks.count()

    def get_tags_by_component(self, obj):
        # Return all default tags + any custom tags grouped by component
        # Flutter uses this to populate the tag grid per component
        tags = ComponentTag.objects.all()
        grouped = {}
        for tag in tags:
            grouped.setdefault(tag.component, []).append({
                'id':    tag.id,
                'label': tag.label,
            })
        return grouped


class MealFeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model  = MealFeedback
        fields = ['id', 'daily_meal', 'overall_stars', 'component_votes',
                  'selected_tags', 'service_issue', 'timestamp']


class EventFeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model  = EventFeedback
        fields = ['id', 'event', 'student_id', 'star_rating', 'comment', 'timestamp']