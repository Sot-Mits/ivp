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
