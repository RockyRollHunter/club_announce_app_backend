from django.shortcuts import render

# Create your views here.
from rest_framework import viewsets
from .models import Event, Announcement
from .serializers import EventSerializer, AnnouncementSerializer

class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer

class AnnouncementViewSet(viewsets.ModelViewSet):
    queryset = Announcement.objects.all()
    serializer_class = AnnouncementSerializer