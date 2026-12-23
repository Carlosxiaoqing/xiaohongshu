#!/usr/bin/env python3
"""Read one explicit laundry-care fixture from stdin. Never operate a washer."""
import json
import sys
import unicodedata

MAX_INPUT = 32768
MOTIONS = ('normal', 'mild', 'very_mild')
COLORS = ('white', 'light', 'dark', 'bright')
FABRICS = ('regular', 'delicate', 'heavy', 'lint')
CARE = ('machine', 'hand_only', 'professional_only', 'no_home_wash')
DYES = ('stable', 'new_or_bleeds')
RESTRICTIONS = ('none', 'alone', 'review')
SOILING = ('normal', 'heavy_or_special')
ITEM_KEYS = {'name', 'care', 'max_c', 'motion', 'color', 'fabric', 'dye', 'restriction', 'soiling'}


class UserError(ValueError):
    pass


def one_object(pairs):
    result = {}
    for key, val in pairs:
        if key in result:
            raise UserError('JSON 不能包含重复字段。')
        result[key] = val
    return result


def reject_constant(_):
    raise UserError('JSON 不接受 NaN 或 Infinity。')


def object_keys(value, allowed, must, location):
    if type(value) is not dict:
        raise UserError(location + '应是对象。')
    if value.keys() - allowed:
        raise UserError(location + '含未支持的字段。')
    if must - value.keys():
        raise UserError(location + '缺少必填字段。')
    return value


def short_name(value, location):
    if type(value) is not str:
        raise UserError(location + '名称应为文字。')
    clean = unicodedata.normalize('NFKC', value)
    allowed_punctuation = ' -_·()'
    if not 1 <= len(clean) <= 40 or clean.strip() != clean or not any(c.isalnum() for c in clean):
        raise UserError(location + '请给 1–40 个字的简短代称。')
    if any(not (unicodedata.category(c)[0] in ('L', 'N', 'M') or c in allowed_punctuation) for c in clean):
        raise UserError(location + '名称只能有文字、数字、空格、短横线、下划线、中点或括号。')
    return clean


def choice(value, options, location):
    if type(value) is not str or value not in options:
        raise UserError(location + '选项不支持。')
    return value


def temp(value, location):
    if type(value) is not int or not 1 <= value <= 95:
        raise UserError(location + '必须是 1–95 的整数摄氏度；未知请勿猜。')
    return value


def list_of(value, lo, hi, location):
    if type(value) is not list or not lo <= len(value) <= hi:
        raise UserError(location + '应为长度 %d–%d 的列表。' % (lo, hi))
    return value


def item_spec(row, idx):
    at = '衣物第 %d 项：' % idx
    item = object_keys(row, ITEM_KEYS, {'name'}, at)
    clean = {'name': short_name(item['name'], at)}
    for key, vals in [('care', CARE), ('motion', MOTIONS), ('color', COLORS), ('fabric', FABRICS),
                      ('dye', DYES), ('restriction', RESTRICTIONS), ('soiling', SOILING)]:
        clean[key] = None if item.get(key) is None else choice(item[key], vals, at + key + ' ')
    clean['max_c'] = None if item.get('max_c') is None else temp(item['max_c'], at + 'max_c ')
    if clean['care'] in CARE[1:] and clean['motion'] is not None:
        raise UserError(at + '非机洗标签与机洗强度冲突，请先确认标签。')
    return clean


def program_spec(row, idx):
    at = '洗衣程序第 %d 项：' % idx
    required = {'name', 'temp_c', 'motion'}
    v = object_keys(row, required, required, at)
    return {'name': short_name(v['name'], at), 'temp_c': temp(v['temp_c'], at),
            'motion': choice(v['motion'], MOTIONS, at + 'motion ')}


def unique_names(entries, label):
    names = [entry['name'].casefold() for entry in entries]
    if len(set(names)) != len(names):
        raise UserError(label + '代称重复，请区分。')


def limit(group, programs):
    # The ceiling is set by whoever allows the coolest water and gentlest mechanics.
    max_c = min(entry['max_c'] for entry in group)
    max_rank = max(MOTIONS.index(entry['motion']) for entry in group)
    max_motion = MOTIONS[max_rank]
    eligible = [] if programs is None else [
        row for row in programs if row['temp_c'] <= max_c and MOTIONS.index(row['motion']) >= max_rank
    ]
    return {
        'items': [item['name'] for item in group],
        'max_c': max_c,
        'max_motion': max_motion,
        'matches': eligible,
        'program_status': 'not_provided' if programs is None else ('within_limits' if eligible else 'none_within_limits'),
    }


def plan(value):
    vv = object_keys(value, {'items', 'programs'}, {'items'}, '顶层：')
    items = [item_spec(i, ix) for ix, i in enumerate(list_of(vv['items'], 1, 100, '衣物'), 1)]
    programs = None if 'programs' not in vv else [
        program_spec(p, ix) for ix, p in enumerate(list_of(vv['programs'], 0, 20, '洗衣程序'), 1)
    ]
    unique_names(items, '衣物')
    if programs is not None:
        unique_names(programs, '程序')

    groups, solo, manual, hold = {}, [], [], []
    labels = ('max_c', 'motion', 'color', 'fabric', 'dye', 'restriction', 'soiling')
    for item in items:
        name = item['name']
        mode = item['care']
        if mode in CARE[1:]:
            manual.append({'name': name, 'care': mode})
            continue

        reasons = []
        if mode is None:
            reasons.append('care_missing')
        if item['restriction'] == 'review':
            reasons.append('other_label_review')
        if item['soiling'] == 'heavy_or_special':
            reasons.append('heavy_or_special_soiling')
        if mode == 'machine':
            reasons += [key + '_missing' for key in labels if item[key] is None]
        if reasons:
            hold.append({'name': name, 'reasons': reasons})
            continue

        # A new or bleeding item stays separate even with matching colors and fabric.
        reviewed_reasons = []
        if item['dye'] == 'new_or_bleeds':
            reviewed_reasons.append('dye_transfer_risk')
        if item['restriction'] == 'alone':
            reviewed_reasons.append('label_alone')
        if reviewed_reasons:
            solo.append(dict(limit([item], programs), reasons=reviewed_reasons))
            continue
        key = (item['color'], item['fabric'])
        groups.setdefault(key, []).append(item)

    batches = [dict(limit(groups[k], programs), color=k[0], fabric=k[1])
               for k in sorted(groups, key=lambda k: (COLORS.index(k[0]), FABRICS.index(k[1])))]
    return {
        'candidate_batches': batches,
        'separate_candidates': solo,
        'not_machine': manual,
        'hold': hold,
        'scope': 'candidate_only_confirm_labels_and_machine_manual',
    }


def run():
    try:
        raw = sys.stdin.buffer.read(MAX_INPUT + 1)
        if not raw or len(raw) > MAX_INPUT:
            raise UserError('请从标准输入提交非空 UTF-8 JSON（不超过 32 KiB）。')
        try:
            data = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=one_object, parse_constant=reject_constant)
        except UserError:
            raise
        except (ValueError, RecursionError):
            raise UserError('标准输入不是受支持的 UTF-8 JSON。')
        result = plan(data)
    except UserError as err:
        sys.stderr.buffer.write((str(err) + '\n').encode('utf-8'))
        return 2
    rendered = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    sys.stdout.buffer.write(rendered.encode('utf-8'))
    return 0


if __name__ == '__main__':
    raise SystemExit(run())
