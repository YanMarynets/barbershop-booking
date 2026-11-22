import datetime

from django import forms

from services.bookings import BookingService
from bookings.models import Service
from users.models import BarberProfile


class FirstStepBookingForm(forms.Form):
    barber = forms.ModelChoiceField(
        queryset=BarberProfile.objects.filter(is_active=True)
    )


class SecondStepBookingForm(forms.Form):
    service = forms.ModelChoiceField(
        queryset=Service.objects.filter(is_active=True)
    )


class ThirdStepBookingForm(forms.Form):
    date = forms.ChoiceField(choices=[])

    def __init__(self, *arg, **kwargs):
        barber = kwargs.pop("barber")
        super().__init__(*arg, **kwargs)
        booking_service = BookingService()
        dates = booking_service.get_barber_available_dates(barber)
        formatted_choices = [
            (date.strftime("%Y-%m-%d"), date.strftime("%d.%m.%Y"))
            for date in dates
        ]
        self.fields["date"].choices = formatted_choices

    def clean_date(self):
        date = self.cleaned_data.get("date")
        return datetime.datetime.strptime(date, "%Y-%m-%d").date()


class FourthStepBookingForm(forms.Form):
    time = forms.ChoiceField(choices=[])

    def __init__(self, *args, **kwargs):
        barber = kwargs.pop("barber")
        date = kwargs.pop("date")
        super().__init__(*args, **kwargs)
        booking_service = BookingService()
        slots = booking_service.get_available_slots(barber=barber, date=date)
        formatted_choices = [
            (slot.strftime("%H:%M"), slot.strftime("%H:%M")) for slot in slots
        ]
        self.fields["time"].choices = formatted_choices
