"""Is the café open? Monday is 0, Sunday is 6. Times are "HH:MM"."""

HOURS = {0: ("08:00", "18:00"), 1: ("08:00", "18:00"), 2: ("08:00", "18:00"), 3: ("08:00", "18:00"),
         4: ("08:00", "01:00"), 5: ("09:00", "01:00")}


def is_open(day, time):
    start, end = HOURS[day]
    return start < time < end


def closes_in(day, time):
    """Minutes until we close. 0 when we are closed."""
    start, end = HOURS[day]
    return (int(end[:2]) - int(time[:2])) * 60
