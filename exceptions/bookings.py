class BookingSlotError(Exception):
    pass


class SlotIsTakenError(BookingSlotError):
    pass


class InvalidBookingSlotError(BookingSlotError):
    pass
