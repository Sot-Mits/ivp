def to_minutes(text):
    hours, minutes = text.split(":")
    return int(hours) * 60 + int(minutes)


def time_diff_minutes(a, b):
    diff = abs(to_minutes(a) - to_minutes(b))
    return min(diff, 720 - diff)


def score_for_error(diff):
    if diff <= 2:
        return 1.0
    if diff <= 10:
        return 0.8
    if diff <= 30:
        return 0.5
    return 0.0


def average_score(errors):
    if not errors:
        return 0.0
    return sum(score_for_error(d) for d in errors) / len(errors)


def angle_to_minutes(theta):
    return int(round(theta / 6.0) % 60)


def angle_to_hour(theta):
    hour = int(round(theta / 30.0) % 12)
    return 12 if hour == 0 else hour


def format_time(hour, minute):
    return "%02d:%02d" % (hour, minute)


def hands_to_time(hands):
    # longest hand is the minute hand
    if not hands:
        return format_time(12, 0)
    by_length = sorted(hands, key=lambda hand: hand[1], reverse=True)
    if len(by_length) == 1:
        # overlap both hands share one angle
        return format_time(
            angle_to_hour(by_length[0][0]), angle_to_minutes(by_length[0][0])
        )
    # drop the second hand and anything shorter
    minute = angle_to_minutes(by_length[0][0])
    # pull the hour hand back by the minute progress
    hour_theta = (by_length[1][0] - minute / 2.0) % 360.0
    hour = angle_to_hour(hour_theta)
    return format_time(hour, minute)
