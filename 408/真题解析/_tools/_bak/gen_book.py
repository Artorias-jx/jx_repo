# -*- coding: utf-8 -*-
import io, re, os

SRC = r'D:\Graduate school entrance exam\jx_repo\408\每日一题\408每日一题.md'
OUT = r'D:\Graduate school entrance exam\jx_repo\408\每日一题\题库错题本.md'

lines = io.open(SRC, encoding='utf-8').read().split('\n')

PART_ABBR = {'一、数据结构': ('数', '数据结构'),
             '二、计算机组成原理': ('组', '计算机组成原理'),
             '三、操作系统': ('OS', '操作系统'),
             '四、计算机网络': ('网', '计算机网络')}

cur_part = None
# 1) 收集索引里的标记
marks = {}   # (abbr, no) -> 'warn'/'star'/''
for l in lines:
    if l.startswith('# '):
        h = l.strip('# ').strip()
        for k in PART_ABBR:
            if h.startswith(k):
                cur_part = k
    m = re.match(r'^> - \[\[#No\.(\d+) .*?\]\]\s*(\S*)\s*$', l)
    if m and cur_part:
        no = int(m.group(1)); flag = m.group(2)
        st = 'warn' if '⚠' in flag else ('star' if '⭐' in flag else '')
        marks[(PART_ABBR[cur_part][0], no)] = st

# 2) 切题块
part = None
blocks = []   # dict(part_abbr, part_name, no, title, source, typ, question, answer, tip)
i = 0
while i < len(lines):
    l = lines[i]
    if l.startswith('# '):
        h = l.strip('# ').strip()
        for k in PART_ABBR:
            if h.startswith(k):
                part = k
    m = re.match(r'^## No\.(\d+) (.+)$', l)
    if m:
        no = int(m.group(1)); title = m.group(2).strip()
        j = i + 1
        while j < len(lines) and not lines[j].startswith('## No.') and not lines[j].startswith('# '):
            j += 1
        body = lines[i + 1:j]
        # 提取字段
        source = typ = ''
        for b in body:
            mm = re.match(r'^\*\*来源\*\*：(.+?)　\*\*题型\*\*：(.+)$', b.strip())
            if mm:
                source = mm.group(1).strip(); typ = mm.group(2).strip(); break
        def slice_between(start_kw, end_kws):
            s = None; out = []
            for k, b in enumerate(body):
                if s is None:
                    if b.strip() == start_kw:
                        s = k + 1
                    continue
                if any(b.strip() == e for e in end_kws):
                    break
                out.append(b)
            return out
        q = slice_between('### 题目', ['### 答案'])
        a = slice_between('### 答案', ['### 我的作答', '### 解析'])
        tip = ''
        for b in body:
            mt = re.match(r'^> \*\*一句话记法\*\*：(.+)$', b.strip())
            if mt:
                tip = mt.group(1).strip(); break
        blocks.append(dict(part=PART_ABBR[part][0], pname=PART_ABBR[part][1],
                           no=no, title=title, source=source, typ=typ,
                           q=q, a=a, tip=tip,
                           mark=marks.get((PART_ABBR[part][0], no), '')))
        i = j
    else:
        i += 1

print('题块数 =', len(blocks))
from collections import Counter
c = Counter((b['part'], b['mark']) for b in blocks)
# 3) 生成
def clean_q(q):
    out = []
    prev_blank = False
    for b in q:
        if b.strip() == '':
            if not prev_blank: out.append('')
            prev_blank = True
        else:
            out.append(b); prev_blank = False
    while out and out[0] == '': out.pop(0)
    while out and out[-1] == '': out.pop()
    return out

def render(b, detail_tip=True):
    o = []
    o.append('#### %s No.%03d %s' % (b['part'], b['no'], b['title']))
    o.append('')
    o.append('- **来源**：%s　**题型**：%s' % (b['source'] or '—', b['typ'] or '—'))
    o.append('')
    for b2 in clean_q(b['q']):
        o.append(b2)
    o.append('')
    o.append('**答案**')
    o.append('')
    for b2 in clean_q(b['a']):
        o.append(b2)
    if detail_tip and b['tip']:
        o.append('')
        o.append('> **记法**：' + b['tip'])
    o.append('')
    o.append('---')
    o.append('')
    return o

PARTS_ORDER = ['数', '组', 'OS', '网']
def group(mark):
    d = {}
    for b in blocks:
        if b['mark'] == mark:
            d.setdefault(b['part'], []).append(b)
    return d

warn, star, ok = group('warn'), group('star'), group('')

def stat_row(ab, name, mark):
    tot = sum(1 for b in blocks if b['part'] == ab)
    w = len(warn.get(ab, [])); s = len(star.get(ab, [])); o = len(ok.get(ab, []))
    return (ab, name, tot, o, s, w)

out = []
out.append('---')
out.append('title: 题库错题本（按做题结果分类）')
out.append('---')
out.append('')
out.append('# 408 每日一题 · 错题本（按做题结果分类）')
out.append('')
out.append('> **全量收录 188 题**：==⚠️ 做错 63 / ⭐ 星号 25 / ✅ 做对 100==。')
out.append('> **每题都带原题（题干 ＋ 选项 ＋ 答案）**，复习不用回题库翻。')
out.append('> 生成日期 2026-12-13；题目内容原样搬运，未改一字。')
out.append('')
out.append('## 〇、三类怎么用')
out.append('')
out.append('| 类别 | 标记 | 含义 | 复习动作 | 频率 |')
out.append('|---|---|---|---|---|')
out.append('| **做错** | ⚠️ | 当初做错了 | 遮答案**重做**，只重做"错的那一步"；做对后把 ⚠️ 改成 ⭐ | **每轮必做** |')
out.append('| **星号题** | ⭐ | 做对但不稳 / 有隐患 | 口述"为什么对"；**说不出来就降级到 ⚠️** | 隔轮做 |')
out.append('| **做对** | — | 做对且思路清楚 | 只看题干回忆解法，不重算 | 考前扫一遍 |')
out.append('')
out.append('## 一、统计')
out.append('')
out.append('| 科目 | 总计 | ✅ 做对 | ⭐ 星号 | ⚠️ 做错 | 错误率 |')
out.append('|---|---:|---:|---:|---:|---:|')
_t = [0,0,0,0]
for ab, name in (('数','数据结构'),('组','计算机组成原理'),('OS','操作系统'),('网','计算机网络')):
    r = stat_row(ab, name, '')
    rate = r[5]/r[2]*100 if r[2] else 0
    out.append('| %s | %d | %d | %d | **%d** | %.0f%% |' % (name, r[2], r[3], r[4], r[5], rate))
    _t = [_t[0]+r[2], _t[1]+r[3], _t[2]+r[4], _t[3]+r[5]]
out.append('| **合计** | **%d** | **%d** | **%d** | **%d** | **%.0f%%** |' % (_t[0],_t[1],_t[2],_t[3],_t[3]/_t[0]*100))
out.append('')
out.append('> ==**错题 63 道占 33.5%；加上星号题 88 道，占 46.8% —— 近一半题目需要回头看。**==')
out.append('')

# 二、做错
out.append('## 二、⚠️ 做错的（63 题）—— 第一优先')
out.append('')
out.append('> 顺序建议：**先按科目刷**（数据结构 → 计组 → OS → 计网），同一科内按题号走。')
out.append('> 每题只看「题目 + 选项」，先自己在纸上做，再往下看答案与记法。')
out.append('')
sec = 0
for ab, name in (('数','数据结构'),('组','计算机组成原理'),('OS','操作系统'),('网','计算机网络')):
    sec += 1
    lst = warn.get(ab, [])
    if not lst: continue
    out.append('### 2.%d %s（%d）' % (sec, name, len(lst)))
    out.append('')
    for b in lst:
        out += render(b)
out.append('')

# 三、星号
out.append('## 三、⭐ 星号题（25 题）—— 第二优先')
out.append('')
out.append('> **过不了这一关就降级**：合上答案，用自己的话说"这题为什么选这个"。说不清 → 当错题重做。')
out.append('')
sec = 0
for ab, name in (('数','数据结构'),('组','计算机组成原理'),('OS','操作系统'),('网','计算机网络')):
    sec += 1
    lst = star.get(ab, [])
    if not lst: continue
    out.append('### 3.%d %s（%d）' % (sec, name, len(lst)))
    out.append('')
    for b in lst:
        out += render(b)
out.append('')

# 四、做对
out.append('## 四、✅ 做对的（100 题）—— 保持')
out.append('')
out.append('> 这一节**不需要重做**，考前扫题干回忆解法即可。若某题看题干时"想不起来怎么下手"，==当场降级到星号==。')
out.append('')
sec = 0
for ab, name in (('数','数据结构'),('组','计算机组成原理'),('OS','操作系统'),('网','计算机网络')):
    sec += 1
    lst = ok.get(ab, [])
    if not lst: continue
    out.append('### 4.%d %s（%d）' % (sec, name, len(lst)))
    out.append('')
    for b in lst:
        out += render(b, detail_tip=True)
out.append('')
out.append('## 五、复刷节奏')
out.append('')
out.append('| 轮次 | 内容 | 备注 |')
out.append('|---|---|---|')
out.append('| 第 1 轮 | §二 全部 63 题 | 遮答案重做，标出"错的那一步" |')
out.append('| 第 2 轮 | 第 1 轮仍错的题 | 只刷二刷还错的，通常剩 1/3 |')
out.append('| 第 3 轮 | §三 25 题 | 口述"为什么对"，说不清降级 |')
out.append('| 考前 | §四 100 题扫题干 + §二/三的记法 | 只看不写 |')
out.append('')

io.open(OUT, 'w', encoding='utf-8', newline='').write('\n'.join(out))
print('写入', OUT, '行数', len(out))

# 校验计数
for ab, nm in (('数','数据结构'),('组','计组'),('OS','OS'),('网','计网')):
    print('%s  ⚠️%d  ⭐%d  ✅%d  合计%d' % (nm, len(warn.get(ab,[])), len(star.get(ab,[])), len(ok.get(ab,[])),
          len(warn.get(ab,[]))+len(star.get(ab,[]))+len(ok.get(ab,[]))))
