"""Offline task-window solver for a small meal plan. Never controls equipment."""
import datetime as dt
import json
import re
import sys

MAX_STATES = 24000
MAX_INPUT = 48 * 1024
MAX_WINDOW = 360


def require(cond, msg):
    if not cond:
        raise ValueError(msg)


def keyed(pairs):
    d = {}
    for k, v in pairs:
        require(k not in d, "JSON 字段不能重复")
        d[k] = v
    return d


def fields(record, required, optional=()):
    require(isinstance(record, dict) and set(required) <= set(record)
            and set(record) <= set(required) | set(optional), "缺少必要字段或出现额外字段")


def distinct(items, label, n, lower=1):
    require(isinstance(items, list) and lower <= len(items) <= n, label+"数量超出范围")
    require(all(isinstance(x, str) and re.fullmatch(r"[a-z][a-z0-9_-]{0,23}",x)
                for x in items) and len(items) == len(set(items)), label+"需用唯一短英文 ID")
    return items


def minute(s):
    require(isinstance(s, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}", s),
            "时间须采用 YYYY-MM-DD HH:MM，无时区后缀")
    t = dt.datetime.strptime(s, "%Y-%m-%d %H:%M")
    require(1900 <= t.year <= 2200, "日期年份须在 1900–2200")
    return t.toordinal()*1440 + t.hour*60 + t.minute


def pretty(t):
    if t is None:
        return None
    d, m = divmod(t, 1440)
    return dt.date.fromordinal(d).isoformat()+f" {m//60:02}:{m%60:02}"


def solve(data, limit=MAX_STATES):
    fields(data, ('start','serve','resources','tasks'))
    start, serve = minute(data['start']), minute(data['serve'])
    horizon = serve-start
    require(1 <= horizon <= MAX_WINDOW, "可用时段须为 1–360 分钟")
    resources = distinct(data['resources'], "资源", 8)
    tasks = data['tasks']
    require(isinstance(tasks, list) and 1<=len(tasks)<=9, "请输入 1–9 个步骤")
    for t in tasks:
        fields(t, ('id','min','uses','after'), ('earliest','latest'))
    ids = distinct([t['id'] for t in tasks], "步骤", 9)
    n = len(ids)
    dur, pre, use, lo, hi, post = [], [], [], [], [], [[] for _ in ids]
    for i,t in enumerate(tasks):
        dur.append(t['min'])
        require(type(dur[-1]) is int and 1<=dur[-1]<=MAX_WINDOW, "耗时须为 1–360 的整数分钟")
        u = distinct(t['uses'], "步骤资源", 8)
        p = distinct(t['after'], "前置步骤", 8, 0)
        require(set(u)<=set(resources), "步骤使用了未定义的资源")
        require(set(p)<=set(ids) and ids[i] not in p, "前置步骤未知或引用自己")
        use.append(frozenset(u))
        pre.append([ids.index(v) for v in p])
        for j in pre[-1]:
            post[j].append(i)
        earliest = minute(t['earliest']) if 'earliest' in t else start
        latest = minute(t['latest']) if 'latest' in t else serve
        require(start<=earliest<=serve and start<=latest<=serve and earliest <= latest,
                "步骤窗口须位于总时段内，且开始不晚于结束")
        lo.append(earliest-start)
        hi.append(latest-start-dur[i])

    order = []
    pending = set(range(n))
    while pending:
        choices = sorted(i for i in pending if not pending.intersection(pre[i]))
        require(choices, "前置步骤形成循环")
        order.extend(choices)
        pending.difference_update(choices)

    def answer(status, reason, **kwargs):
        return dict(status=status, reason=reason, serve=pretty(serve), **kwargs)

    for res in resources:
        busy = sum(dur[i] for i in range(n) if res in use[i])
        if busy>horizon:
            return answer("impossible","resource_total", resource=res, need=busy, have=horizon)

    for i in order:
        if pre[i]:
            lo[i] = max(lo[i], max(lo[j]+dur[j] for j in pre[i]))
    for i in reversed(order):
        if post[i]:
            hi[i] = min(hi[i], min(hi[j]-dur[i] for j in post[i]))
    for i in order:
        if lo[i]>hi[i]:
            return answer("impossible","window_or_chain", task=ids[i])

    # Interval domains are in integer minutes. Use precedence bounds and
    # eliminate values that would overlap an already-placed shared resource.
    # Limit attempts, not elapsed time, to keep repeated runs deterministic.
    neighbors = [[j for j in range(n) if i!=j and use[i]&use[j]] for i in range(n)]
    assigned = {}
    states = 0

    def search(a,b):
        nonlocal states
        states+=1
        if states>limit:
            return None
        if len(assigned)==n:
            return True
        chosen = -1
        values = None
        for i in range(n):
            if i in assigned:
                continue
            domain = [p for p in range(b[i],a[i]-1,-1)
                      if all(j not in assigned or p+dur[i]<=assigned[j]
                             or assigned[j]+dur[j]<=p for j in neighbors[i])]
            if not domain:
                return False
            if values is None or len(domain)<len(values):
                chosen,values=i,domain
        i = chosen
        for p in values:
            a1,b1=a[:],b[:]
            a1[i]=b1[i]=p
            for j in order:
                if pre[j]:
                    a1[j]=max(a1[j],max(a1[k]+dur[k] for k in pre[j]))
            for j in reversed(order):
                if post[j]:
                    b1[j]=min(b1[j],min(b1[k]-dur[j] for k in post[j]))
            if any(l>r for l,r in zip(a1,b1)):
                continue
            assigned[i]=p
            out=search(a1,b1)
            if out is not False:
                return out
            del assigned[i]
        return False

    found = search(lo,hi)
    if found is None:
        return answer("undecided","search_limit", states=limit)
    if not found:
        return answer("impossible","resource_windows_conflict")

    slots = []
    for i,s in sorted(assigned.items(),key=lambda z:(z[1],z[0])):
        e=s+dur[i]
        require(lo[i]<=s<=hi[i] and all(assigned[j]+dur[j]<=s for j in pre[i]),"内部日期校验失败")
        require(all(e<=assigned[j] or assigned[j]+dur[j]<=s for j in neighbors[i]),"内部资源校验失败")
        slots.append({"id":ids[i], "start":pretty(start+s), "end":pretty(start+e),
                      "uses": sorted(use[i]), "minutes":dur[i]})
    return answer("scheduled", "feasible_plan", slots=slots)


def main():
    try:
        b = sys.stdin.buffer.read(MAX_INPUT+1)
        require(len(b)<=MAX_INPUT, "输入不得超过 48 KiB")
        data=json.loads(b.decode('utf-8'), object_pairs_hook=keyed)
        result=solve(data)
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        result={"status":"error","reason":"请检查 UTF-8 JSON 的格式和嵌套"}
    except ValueError as err:
        result={"status":"error","reason":str(err)[:180]}
    print(json.dumps(result, ensure_ascii=True))
    return 2 if result['status']=="error" else 0


if __name__ == '__main__':
    sys.exit(main())
