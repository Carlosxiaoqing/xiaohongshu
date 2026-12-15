"""Equal splits in integer fen, with rotating remainders. No payment capability."""
from collections import defaultdict
import json
import re
import sys


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def unique_keys(pairs):
    out = {}
    for k, v in pairs:
        require(k not in out, "JSON 字段重复")
        out[k] = v
    return out


def keys(obj, fields):
    require(isinstance(obj, dict) and set(obj) == set(fields.split()), "字段缺失或存在多余字段")


def cents(s):
    require(isinstance(s, str) and re.fullmatch(r"(0|[1-9][0-9]{0,5})(\.[0-9]{1,2})?", s),
            "金额需为十进制字符串，至多六位整数和两位小数")
    a, _, b = s.partition(".")
    result = 100 * int(a) + int(b.ljust(2, "0"))
    require(result > 0, "金额必须为正")
    return result


def money(n):
    return ("-" if n < 0 else "") + f"{abs(n) // 100}.{abs(n) % 100:02}"


def solve(data):
    keys(data, "currency people expenses repaid")
    require(data["currency"] == "CNY", "仅支持同一轮人民币账单")
    people = data["people"]
    require(isinstance(people,list) and 2 <= len(people) <= 26 and
            all(isinstance(p,str) and re.fullmatch("[A-Z]",p) for p in people)
            and len(set(people)) == len(people), "请使用 2–26 个不重复的 A–Z 代号")
    expenses, repaid = data["expenses"], data["repaid"]
    require(isinstance(expenses,list) and 1 <= len(expenses) <= 200 and
            isinstance(repaid,list) and len(repaid) <= 200, "需 1–200 笔消费、0–200 笔已还款")
    paid, owed, sent, got = [{p:0 for p in people} for _ in range(4)]
    ids, seen, review, rows = set(), {}, [], []
    cursors = defaultdict(int)

    def record(item, fingerprint):
        key = item["id"]
        require(isinstance(key,str) and re.fullmatch("[A-Za-z0-9_-]{1,32}",key) and key not in ids,
                "条目 ID 格式错误或重复")
        ids.add(key)
        if fingerprint in seen:
            review.append("核对是否重复：" + seen[fingerprint] + " 和 " + key)
        else:
            seen[fingerprint] = key

    for e in expenses:
        keys(e, "id paid_by amount split")
        payer, members, value = e["paid_by"], e["split"], cents(e["amount"])
        require(payer in people and isinstance(members,list) and 1 <= len(members) <= len(people)
                and all(p in people for p in members) and len(set(members)) == len(members),
                "付款或分摊名单有误")
        group = tuple(p for p in people if p in members)
        record(e, ("expense",payer,value,group))
        paid[payer] += value
        base, remainder = divmod(value,len(group))
        start = cursors[group]
        extras = (group+group)[start:start+remainder]
        cursors[group] = (start+remainder) % len(group)
        shares = {p:base+int(p in extras) for p in group}
        require(sum(shares.values()) == value, "逐笔分摊校验失败")
        for p,v in shares.items():
            owed[p] += v
        rows.append({"id":e["id"], "shares":{p:money(v) for p,v in shares.items()},
                     "extra_fen":list(extras)})

    for r in repaid:
        keys(r,"id from to amount")
        a,b,value = r["from"], r["to"], cents(r["amount"])
        require(a in people and b in people and a != b, "已还款方向错误")
        record(r, ("repaid",a,b,value))
        sent[a] += value
        got[b] += value

    balances, summary = {}, {}
    for p in people:
        initial = paid[p]-owed[p]
        net = initial+sent[p]-got[p]
        if sent[p] > max(0,-initial) or got[p] > max(0,initial):
            review.append(p+" 的已还或已收超过本轮原净额，核对是否有代转或遗漏")
        balances[p] = net
        summary[p] = dict(zip(["paid","share","sent","received","net"],
                              map(money,[paid[p],owed[p],sent[p],got[p],net])))
    total = sum(paid.values())
    require(total==sum(owed.values()) and sum(balances.values())==0, "整组校验失败")
    transfers=[]
    for a in people:
        for b in people:
            if balances[a] >= 0:
                break
            if balances[b] <= 0:
                continue
            amount = min(-balances[a], balances[b])
            transfers.append({"from":a,"to":b,"amount":money(amount)})
            balances[a] += amount
            balances[b] -= amount
    require(not any(balances.values()), "草案未能核平")
    return {"currency":"CNY", "total":money(total), "expenses":rows, "people":summary,
            "review":review, "draft":transfers}


def main():
    raw = sys.stdin.buffer.read(262145)
    try:
        require(len(raw)<=262144,"输入超过 256 KiB")
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_keys)
        result = solve(data)
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        result = {"error":"请检查 UTF-8 JSON 格式和嵌套"}
    except ValueError as err:
        result = {"error":str(err)[:200]}
    print(json.dumps(result,ensure_ascii=True))
    return 2 if "error" in result else 0


if __name__=="__main__":
    sys.exit(main())
