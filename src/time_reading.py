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


def _circular_diff(a, b):
    diff = abs(a - b) % 360.0
    return min(diff, 360.0 - diff)


def _assignment(hour_theta, minute_theta):
    minute = angle_to_minutes(minute_theta)
    adjusted = (hour_theta - minute / 2.0) % 360.0
    hour = angle_to_hour(adjusted)
    model = (hour % 12) * 30.0 + minute / 2.0
    return hour, minute, _circular_diff(hour_theta, model)


def hands_to_time(hands):
    if not hands:
        return format_time(12, 0)
    by_length = sorted(hands, key=lambda hand: hand[1], reverse=True)
    if len(by_length) == 1:
        # overlap both hands share one angle
        return format_time(
            angle_to_hour(by_length[0][0]), angle_to_minutes(by_length[0][0])
        )
    theta0 = by_length[0][0]
    theta1 = by_length[1][0]
    hour0, minute0, err0 = _assignment(theta1, theta0)
    hour1, minute1, err1 = _assignment(theta0, theta1)
    # near tie keeps the longer hand as minute
    if abs(err0 - err1) < 2.5:
        hour, minute, hour_theta, err = hour0, minute0, theta1, err0
    elif err1 < err0:
        hour, minute, hour_theta, err = hour1, minute1, theta0, err1
    else:
        hour, minute, hour_theta, err = hour0, minute0, theta1, err0
    # tilted faces snap the hour without minute progress
    if err > 12.0:
        hour = angle_to_hour(hour_theta)
    return format_time(hour, minute)


def read_time_from_hands(hands, min_run=0.4):
    # longest run is the minute hand
    if not hands:
        return format_time(12, 0)
    if len(hands) == 1:
        return format_time(angle_to_hour(hands[0][0]), angle_to_minutes(hands[0][0]))
    minute_theta = hands[0][0]
    minute = angle_to_minutes(minute_theta)
    best = None
    for theta, run in hands[1:4]:
        if run < min_run:
            continue
        hour = angle_to_hour((theta - minute / 2.0) % 360)
        err = _circular_diff(theta, (hour % 12) * 30 + minute / 2.0)
        if best is None or err < best[0]:
            best = (err, hour)
    if best is None:
        hour_theta = hands[1][0]
        hour = angle_to_hour((hour_theta - minute / 2.0) % 360)
    else:
        hour = best[1]
    return format_time(hour, minute)
