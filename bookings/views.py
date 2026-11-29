import datetime

from django.contrib import messages
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
)
from django.shortcuts import redirect
from django.views import generic, View
from formtools.wizard.views import SessionWizardView


from bookings.forms import (
    FirstStepBookingForm,
    SecondStepBookingForm,
    ThirdStepBookingForm,
    FourthStepBookingForm,
)
from bookings.models import BarberProfile, Service, Booking
from exceptions.bookings import InvalidBookingSlotError, SlotIsTakenError
from services.bookings import BookingService


class HomeView(generic.TemplateView):
    template_name = "booking/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["barbers"] = BarberProfile.objects.filter(is_active=True)[:3]
        context["services"] = Service.objects.filter(is_active=True)[:3]

        return context


class BarberListView(generic.ListView):
    model = BarberProfile
    template_name = "booking/barber_list.html"
    context_object_name = "barbers"


class BarberDetailView(generic.DetailView):
    model = BarberProfile
    template_name = "booking/barber_detail.html"
    context_object_name = "barber"


class ServiceListView(generic.ListView):
    model = Service
    template_name = "booking/service_list.html"
    context_object_name = "services"


class BookingListView(LoginRequiredMixin, generic.ListView):
    model = Booking
    template_name = "booking/booking_list.html"

    def get_queryset(self):
        return (
            Booking.objects
            .filter(
                client__user=self.request.user,
                status=Booking.BookingStatus.CONFIRMED,
            )
            .select_related(
                "barber__user",
                "service",
            )
        )


class BarberBookingListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    generic.ListView,
):
    model = Booking
    template_name = "booking/barber_booking_list.html"
    permission_required = "bookings.view_booking"
    raise_exception = True

    def get_queryset(self):
        return (
            Booking.objects
            .filter(barber__user=self.request.user)
            .select_related(
                "client__user",
                "service",
            )
            .order_by("start_at")
        )


class BookingCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    SessionWizardView
):
    permission_required = "bookings.add_booking"
    raise_exception = True
    template_name = "booking/booking_create.html"
    form_list = [
        ("barber", FirstStepBookingForm),
        ("service", SecondStepBookingForm),
        ("date", ThirdStepBookingForm),
        ("time", FourthStepBookingForm),
    ]

    def get_form_kwargs(self, step=""):
        kwargs = super().get_form_kwargs(step)

        if step == "date":
            barber_data = self.get_cleaned_data_for_step("barber")
            barber = barber_data["barber"]
            kwargs["barber"] = barber

        if step == "time":
            date_data = self.get_cleaned_data_for_step("date")
            barber_data = self.get_cleaned_data_for_step("barber")

            barber = barber_data["barber"]
            date = date_data["date"]

            kwargs["barber"], kwargs["date"] = barber, date

        return kwargs

    def done(self, form_list, **kwargs):
        all_cleaned_data = self.get_all_cleaned_data()

        date_data = all_cleaned_data["date"]
        time_data = all_cleaned_data["time"]

        time_data = datetime.datetime.strptime(time_data, "%H:%M").time()

        start_at = datetime.datetime.combine(date_data, time_data)
        barber = all_cleaned_data["barber"]
        service = all_cleaned_data["service"]

        try:
            BookingService.create_booking(
                client=self.request.user.client,
                barber=barber,
                start_at=start_at,
                service=service,
            )
            return redirect("booking:booking-list")
        except InvalidBookingSlotError:
            messages.error(self.request, "This is invalid time slot")
        except SlotIsTakenError:
            messages.error(self.request, "This time slot is already taken")
        return self.render_goto_step("time")


class BookingCancellationView(LoginRequiredMixin, View):
    def post(self, request, pk):
        booking = Booking.objects.get(pk=pk, client=request.user.client)
        booking.status = Booking.BookingStatus.CANCELED
        booking.save()

        return redirect("booking:booking-list")


class BookingStatusUpdateView(
    LoginRequiredMixin, PermissionRequiredMixin, View
):
    permission_required = "bookings.change_booking"
    raise_exception = True

    def post(self, request, pk):
        booking = Booking.objects.get(pk=pk, barber=request.user.barber)
        status = request.POST["status"]
        booking.status = status
        booking.save()
        return redirect("booking:barber-booking-list")
