"""Optional weather advice and an explicitly chosen fixed period direction."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone, time
from math import isfinite
from zoneinfo import ZoneInfo
from .compiler import PlanError
from .planning import validate_calendar


def celsius(value, unit):
    if type(value) not in (int, float) or not isfinite(value) or unit not in ('C', 'F', '°C', '°F'):
        return None
    result = (value - 32) * 5 / 9 if unit in ('F', '°F') else value
    return result if -60 <= result <= 60 else None


def period_defaults(settings, snapshot):
    """Copy the matching choice; never rewrite instance defaults or another week."""
    defaults = deepcopy(settings.get('climate_defaults'))
    choice = settings.get('climate_period')
    if (defaults and (defaults['scope'] == 'one_system' or defaults.get('systems')) and isinstance(choice, dict)
            and choice.get('start') == snapshot['preparation_start'] and choice.get('end') == snapshot['end']
            and choice.get('direction') in ('cool', 'heat')):
        defaults['direction'] = choice['direction']
    return defaults


def period_choice(snapshot, direction, now):
    cal = validate_calendar(snapshot)
    if direction not in ('cool', 'heat') or cal['start'] <= now:
        raise PlanError('climate_period_invalid')
    return {'start': snapshot['preparation_start'], 'end': snapshot['end'], 'direction': direction}


def analyze_forecast(snapshot, rows, unit, targets, unknown_targets=0, margin_c=3):
    """Analyze bounded hourly samples; gaps never become implicit cold weather."""
    cal = validate_calendar(snapshot)
    if type(margin_c) not in (int, float) or not isfinite(margin_c) or not 1 <= margin_c <= 10:
        raise PlanError('climate_margin_invalid')
    start, end = cal['preparation_start'], cal['end']
    zone = ZoneInfo(snapshot['timezone'])
    values = [v for v in targets if type(v) in (int, float) and isfinite(v) and 5 <= v <= 40]
    comparison = values + ([21.5, 22] if unknown_targets or not values else [])
    low, high = min(comparison), max(comparison)
    samples, duplicates = {}, set()
    for row in (rows[:1000] if isinstance(rows, list) else []):
        if not isinstance(row, dict): continue
        temp = celsius(row.get('temperature'), unit)
        try:
            stamp = datetime.fromisoformat(row['datetime']).astimezone(timezone.utc) if isinstance(row.get('datetime'), str) and datetime.fromisoformat(row['datetime']).utcoffset() is not None else None
        except (ValueError, OverflowError): stamp = None
        if temp is None or stamp is None or stamp >= end or stamp + timedelta(hours=1) <= start: continue
        if stamp in samples and samples[stamp] != temp: duplicates.add(stamp)
        samples[stamp] = temp
    for stamp in duplicates: samples.pop(stamp)
    # Split by explicit local 07:00/19:00 boundaries, preserving timezone/DST offsets.
    cuts = {start, end}
    day = start.astimezone(zone).date()
    while day <= end.astimezone(zone).date():
        for hour in (7, 19):
            point = datetime.combine(day, time(hour), zone)
            if start < point < end: cuts.add(point)
        day += timedelta(days=1)
    cuts = sorted(point.astimezone(timezone.utc) for point in cuts)
    buckets = {k: {'expected': 0, 'covered': 0, 'values': []} for k in ('day', 'night')}
    for left, right in zip(cuts, cuts[1:]):
        key = 'day' if 7 <= (left + (right-left)/2).astimezone(zone).hour < 19 else 'night'
        bucket = buckets[key]; bucket['expected'] += (right-left).total_seconds()
        intervals = []
        for stamp, temp in samples.items():
            a, b = max(left, stamp), min(right, stamp+timedelta(hours=1))
            if a < b: intervals.append((a,b)); bucket['values'].append(temp)
        until = left
        for a,b in sorted(intervals):
            bucket['covered'] += max(0, (b-max(a,until)).total_seconds()); until = max(until,b)
    summaries = {}
    for key, b in buckets.items():
        summaries[key] = {'low_c': round(min(b['values']),2) if b['values'] else None,
                          'high_c': round(max(b['values']),2) if b['values'] else None,
                          'coverage_percent': round(100*b['covered']/b['expected'],1) if b['expected'] else 0}
    complete = all(b['expected'] > 0 and b['covered'] >= b['expected']-1 for b in buckets.values())
    maximum = max(samples.values()) if samples else None
    direction, reason = None, 'incomplete'
    if complete:
        if maximum <= low-margin_c: direction, reason = 'heat', 'cold'
        elif maximum > high: direction, reason = 'cool', 'warm'
        else: direction, reason = 'cool', 'bias'
    return {'direction': direction, 'reason': reason, 'day': summaries['day'], 'night': summaries['night'],
            'target_low_c': round(low,2), 'target_high_c': round(high,2), 'known_targets': len(values), 'unknown_targets': unknown_targets,
            'fallback_targets': bool(unknown_targets or not values), 'heating_margin_c': margin_c,
            'sample_count': len(samples), 'start': snapshot['preparation_start'], 'end': snapshot['end'], 'timezone': snapshot['timezone']}
