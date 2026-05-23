from django.db import models
from django.db.models import Max

class Club(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    instagram_handle = models.CharField(max_length=50, blank=True)
    logo_url = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Clubs"
        ordering = ['name']  # Optional: sorts clubs alphabetically in admin

def get_default_club():
    max_id = Club.objects.aggregate(Max('id'))['id__max'] #Find the biggest ID in Club table
    # Example: if clubs have ID 1,3,5 → max_id = 5
    # If no clubs → max_id = None
    return max_id + 1 if max_id is not None else 1 
    # If there are clubs → return next number (e.g., 5+1=6)
    # If no clubs → return 1 (safe starting point)
class Event(models.Model):
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='events', default=get_default_club)
    # get_default_club() calls the function immediately when Django loads models 
    #→ returns a number (e.g., 5) → all new events get club ID 5 forever (bad — static)
    title = models.CharField(max_length=200)
    description = models.TextField()
    start_time = models.DateTimeField()  # Consider renaming to start_time for clarity
    end_time = models.DateTimeField(null=True, blank=True)  # Future-proof
    location = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    official_link = models.URLField(blank=True)  # For Instagram post link

    def __str__(self):
        return f"{self.title} - {self.club.name} - {self.start_time.strftime('%b %d, %Y')}"

    class Meta:
        ordering = ['-start_time']  # Newest events first


class Announcement(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='announcements')
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Announcement for {self.event.title} at {self.timestamp.strftime('%Y-%m-%d %H:%M')}"
        
class Registration(models.Model):
    event         = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    student_id    = models.CharField(max_length=50)
    email         = models.EmailField()
    qr_hash_token = models.CharField(max_length=64, unique=True, db_index=True)
    is_checked_in = models.BooleanField(default=False)
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [('event', 'student_id')]  # one registration per student per event

    def __str__(self):
        return f'{self.student_id} → {self.event.title}'

class DailyMeal(models.Model):
    MEAL_TYPE_CHOICES = [
        ('breakfast', 'Breakfast'),
        ('lunch',     'Lunch'),
    ]
    SET_CHOICES = [
        (1, 'Set 1'),
        (2, 'Set 2'),
        (3, 'Set 3 (Congee)'),
    ]
    date        = models.DateField()
    meal_type   = models.CharField(max_length=10, choices=MEAL_TYPE_CHOICES, default='lunch')
    set_number  = models.IntegerField(choices=SET_CHOICES, null=True, blank=True)
    photo_url   = models.URLField(blank=True, null=True)
    # Components stored as JSON — flexible for breakfast (fewer) vs lunch (full tray)
    # e.g. {"protein": "Grilled Pork", "soup": "Papaya Soup", "rice": "Steamed Rice",
    #        "vegetables": "Morning Glory", "dessert": "Orange"}
    components  = models.JSONField(default=dict)
    is_active   = models.BooleanField(default=True)

    class Meta:
        ordering = ['-date', 'set_number']
        # One set per meal type per day
        unique_together = [('date', 'meal_type', 'set_number')]

    def __str__(self):
        set_label = f'Set {self.set_number}' if self.set_number else ''
        return f'{self.get_meal_type_display()} {set_label} — {self.date}'


class ComponentTag(models.Model):
    COMPONENT_CHOICES = [
        ('protein',    'Protein'),
        ('vegetables', 'Vegetables'),
        ('soup',       'Soup'),
        ('rice',       'Rice'),
        ('dessert',    'Dessert/Drink'),
        ('special',    'Special'),
    ]
    component  = models.CharField(max_length=20, choices=COMPONENT_CHOICES)
    label      = models.CharField(max_length=100)
    is_default = models.BooleanField(default=False)
    # Default = always auto-loaded for that component
    # Non-default = saved custom, selectable from library

    class Meta:
        unique_together = [('component', 'label')]
        ordering = ['-is_default', 'component', 'label']

    def __str__(self):
        marker = '★' if self.is_default else '○'
        return f'{marker} [{self.get_component_display()}] {self.label}'


class MealFeedback(models.Model):
    daily_meal      = models.ForeignKey(DailyMeal, on_delete=models.CASCADE,
                                        related_name='feedbacks')
    overall_stars   = models.IntegerField()   # 1–5, always required
    # Only populated if overall_stars <= 3
    # e.g. {"protein": false, "soup": true, "rice": true}
    # false = thumbs down, true = thumbs up
    component_votes = models.JSONField(default=dict, blank=True)
    # List of tag labels selected
    # e.g. ["Too cold", "Small portion"]
    selected_tags   = models.JSONField(default=list, blank=True)
    service_issue   = models.TextField(blank=True)
    timestamp       = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.overall_stars}★ — {self.daily_meal}'

class EventFeedback(models.Model):
    event       = models.ForeignKey(Event, on_delete=models.CASCADE,
                                    related_name='feedbacks')
    student_id  = models.CharField(max_length=50)
    star_rating = models.IntegerField()
    comment     = models.TextField(blank=True)
    timestamp   = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [('event', 'student_id')]

    def __str__(self):
        return f'{self.star_rating}★ — {self.event.title} by {self.student_id}'