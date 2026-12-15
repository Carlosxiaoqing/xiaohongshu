"""Backward planning in local wall time, assuming a single fixed UTC offset."""
from datetime import datetime, timedelta
import json
import sys

FMT = '%Y-%m-%d %H:%M'


def clock(raw):
    if not isinstance(raw, str):
        raise ValueError('需要本地日期和时刻')
    try:
        dt = datetime.strptime(raw, FMT)
    except (ValueError, OverflowError):
        raise ValueError('日期无效，请按 YYYY-MM-DD HH:MM 填写') from None
    if dt.isoformat(' ', timespec='minutes') != raw:
        raise ValueError('时刻格式应为 YYYY-MM-DD HH:MM')
    return dt


def mins(n):
    if type(n) is not int or not 0 <= n <= 10080:
        raise ValueError('每段时长限 0 至 10080 整分钟')
    return timedelta(minutes=n)


def stamp(dt):
    return dt.isoformat(' ', timespec='minutes')


def plan(data):
    if type(data) is not dict or set(data) != {'deadline', 'prep', 'buffer', 'routes'}:
        raise ValueError('仅接受 deadline、prep、buffer、routes 四个必填字段')
    deadline = clock(data['deadline'])
    prep = mins(data['prep'])
    buffer = mins(data['buffer'])
    routes = data['routes']
    if not isinstance(routes, list) or not 1 <= len(routes) <= 10:
        raise ValueError('需要 1 至 10 条路线')
    output = []
    seen = set()
    for item in routes:
        if type(item) is not dict or set(item) not in (
                {'name', 'min', 'max'}, {'name', 'min', 'max', 'earliest'}):
            raise ValueError('路线必须提供 name、min、max，可选 earliest')
        name = item['name']
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 30 or not name.isprintable():
            raise ValueError('路线名称需为 1 至 30 个可见字符')
        name = name.strip()
        if name in seen:
            raise ValueError('路线名称不能重复')
        seen.add(name)
        low, high = mins(item['min']), mins(item['max'])
        if low > high:
            raise ValueError('最短时间不能超过最长时间')
        leave = deadline - buffer - high
        earliest = clock(item['earliest']) if 'earliest' in item else None
        trial = max(earliest, leave) if earliest else leave
        start, end = trial + low, trial + high
        if start > deadline:
            status = '即便最快也会迟到'
        elif end > deadline:
            status = '存在迟到风险'
        elif trial > leave:
            status = '可能挤占缓冲'
        else:
            status = '能保留缓冲'
        output.append({
            'route': name, 'status': status,
            'prep_by': stamp(leave - prep), 'leave_by': stamp(leave),
            'scenario_leave': stamp(trial), 'scenario_prep': stamp(trial - prep),
            'arrival': [stamp(start), stamp(end)],
            'shortfall_minutes': (trial - leave) // timedelta(minutes=1),
            'worst_slack_minutes': (deadline - end) // timedelta(minutes=1),
        })
    return {'deadline': stamp(deadline), 'plans': output}


def no_duplicates(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError('输入存在重复字段')
        obj[k] = v
    return obj


def main():
    try:
        raw = sys.stdin.buffer.read(32769)
        if len(raw) > 32768:
            raise ValueError('输入超过 32 KiB')
        data = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=no_duplicates)
        result = plan(data)
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        result = {'error': '需要一份 UTF-8 JSON 对象'}
    except OverflowError:
        result = {'error': '计算结果超出日期范围'}
    except ValueError as exc:
        result = {'error': str(exc)}
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False) + '\n').encode('utf-8'))
    return 2 if 'error' in result else 0


if __name__ == '__main__':
    sys.exit(main())
