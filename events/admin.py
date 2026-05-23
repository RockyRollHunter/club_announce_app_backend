from django import forms
from django.contrib import admin
from .models import (Club, Event, Announcement, Registration,
                     DailyMeal, ComponentTag, MealFeedback, EventFeedback)


admin.site.register(Club)
admin.site.register(Event)
admin.site.register(Announcement)
admin.site.register(Registration)
admin.site.register(MealFeedback)
admin.site.register(EventFeedback)


@admin.register(ComponentTag)
class ComponentTagAdmin(admin.ModelAdmin):
    list_display = ['label', 'component', 'is_default']
    list_filter  = ['component', 'is_default']
    ordering     = ['-is_default', 'component']


class DailyMealAdminForm(forms.ModelForm):
    # Separate text fields — admin fills these, code converts to JSON
    protein    = forms.CharField(label='Món mặn', required=False)
    vegetables = forms.CharField(label='Rau', required=False)
    soup       = forms.CharField(label='Canh', required=False)
    rice       = forms.CharField(label='Cơm', required=False)
    dessert    = forms.CharField(label='Tráng miệng / Đồ uống', required=False)
    special    = forms.CharField(label='Món đặc biệt (nếu có)', required=False)

    class Meta:
        model  = DailyMeal
        fields = ['date', 'meal_type', 'set_number', 'photo_url', 'is_active']
        # components is excluded — built from the fields above

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Pre-fill fields from existing JSON when editing
        if self.instance and self.instance.components:
            c = self.instance.components
            self.fields['protein'].initial    = c.get('protein', '')
            self.fields['vegetables'].initial = c.get('vegetables', '')
            self.fields['soup'].initial       = c.get('soup', '')
            self.fields['rice'].initial       = c.get('rice', '')
            self.fields['dessert'].initial    = c.get('dessert', '')
            self.fields['special'].initial    = c.get('special', '')

    def save(self, commit=True):
        instance = super().save(commit=False)
        # Build components JSON from individual fields
        instance.components = {
            k: v for k, v in {
                'protein':    self.cleaned_data.get('protein', ''),
                'vegetables': self.cleaned_data.get('vegetables', ''),
                'soup':       self.cleaned_data.get('soup', ''),
                'rice':       self.cleaned_data.get('rice', ''),
                'dessert':    self.cleaned_data.get('dessert', ''),
                'special':    self.cleaned_data.get('special', ''),
            }.items() if v  # only include non-empty fields
        }
        if commit:
            instance.save()
        return instance


@admin.register(DailyMeal)
class DailyMealAdmin(admin.ModelAdmin):
    form         = DailyMealAdminForm
    list_display = ['__str__', 'date', 'meal_type', 'set_number', 'is_active']
    list_filter  = ['meal_type', 'date', 'is_active']
    ordering     = ['-date', 'set_number']