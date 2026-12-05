#!/usr/bin/env python3
"""Build the single-page course from content/*.txt and template.html into docs/index.html."""
import html, pathlib, re, sys

ROOT = pathlib.Path(__file__).parent
LINK = re.compile(r'\[([^\]]+)\]\((https?://[^\s)]+)\)')
CALLOUTS = {'!pp ': ('pp', 'Practice point'), '!new ': ('new', 'What changed'), '!warn ': ('warn', 'Caution')}


def fmt(t):
    t = html.escape(t, quote=False)
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)


def inline(s):
    out, pos = [], 0
    for m in LINK.finditer(s):
        out.append(fmt(s[pos:m.start()]))
        out.append('<a href="%s" rel="noopener">%s</a>' % (html.escape(m.group(2), quote=True), fmt(m.group(1))))
        pos = m.end()
    out.append(fmt(s[pos:]))
    return ''.join(out)


def plain(s):
    return LINK.sub(lambda m: m.group(1), s).replace('**', '')


def render_blocks(lines):
    """Paragraphs, bullet lists, tables and callouts."""
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        if ln.startswith('## '):
            out.append('<h3>%s</h3>' % inline(ln[3:].strip()))
            i += 1
        elif ln.startswith('- '):
            items = []
            while i < len(lines) and lines[i].startswith('- '):
                items.append('<li>%s</li>' % inline(lines[i][2:].strip()))
                i += 1
            out.append('<ul>%s</ul>' % ''.join(items))
        elif ln.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append([c.strip() for c in lines[i][1:].split('|')])
                i += 1
            head, body = rows[0], rows[1:]
            for r in body:
                if len(r) != len(head):
                    sys.exit('Table row width mismatch: %r' % r)
            cls = ' class="stack"' if len(head) >= 3 else ''
            th = ''.join('<th scope="col">%s</th>' % inline(c) for c in head)
            trs = ''.join('<tr>%s</tr>' % ''.join(
                '<td data-l="%s">%s</td>' % (html.escape(plain(head[k]), quote=True), inline(c)) for k, c in enumerate(r)) for r in body)
            out.append('<div class="tw"><table%s><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cls, th, trs))
        elif ln[:ln.find(' ') + 1] in CALLOUTS:
            key = ln[:ln.find(' ') + 1]
            cls, label = CALLOUTS[key]
            out.append('<div class="co %s"><b class="k">%s</b>%s</div>' % (cls, label, inline(ln[len(key):].strip())))
            i += 1
        else:
            out.append('<p>%s</p>' % inline(ln.strip()))
            i += 1
    return '\n'.join(out)


def parse(text):
    mods, cur, mode = [], None, None
    for raw in text.splitlines():
        ln = raw.rstrip()
        if ln.startswith('@module '):
            mid, part, title, mins = [x.strip() for x in ln[8:].split('|')]
            cur = dict(id=mid, part=part, title=title, mins=int(mins), lead='', obj=[], body=[], case=None, quiz=[], src=[], reflect='')
            mods.append(cur)
            mode = None
        elif ln.startswith('@lead '):
            cur['lead'] = ln[6:].strip()
        elif ln == '@obj':
            mode = 'obj'
        elif ln.startswith('@case '):
            cur['case'] = dict(title=ln[6:].strip(), story=[], ask=[], disc=[])
            mode = 'case'
        elif ln == '@quiz':
            mode = 'quiz'
        elif ln == '@src':
            mode = 'src'
        elif ln.startswith('@reflect '):
            cur['reflect'] = ln[9:].strip()
            mode = None
        elif ln.startswith('@'):
            sys.exit('Unknown directive: ' + ln)
        elif mode == 'obj':
            if ln.startswith('- '):
                cur['obj'].append(ln[2:].strip())
            elif ln.startswith('## '):
                mode = 'body'
                cur['body'].append(ln)
        elif mode == 'body':
            cur['body'].append(ln)
        elif mode == 'case':
            c = cur['case']
            if ln.startswith('? '):
                c['ask'].append(ln[2:].strip())
            elif ln.startswith('> '):
                c['disc'].append(ln[2:].strip())
            elif ln.strip():
                c['story'].append(ln.strip())
        elif mode == 'quiz':
            if ln.startswith('Q '):
                cur['quiz'].append(dict(q=ln[2:].strip(), opts=[], c=None, exp=''))
            elif ln.startswith(('- ', '+ ')):
                q = cur['quiz'][-1]
                if ln[0] == '+':
                    if q['c'] is not None:
                        sys.exit('Two correct answers: ' + q['q'])
                    q['c'] = len(q['opts'])
                q['opts'].append(ln[2:].strip())
            elif ln.startswith('= '):
                cur['quiz'][-1]['exp'] = ln[2:].strip()
        elif mode == 'src':
            if ln.startswith('- '):
                bits = ln[2:].split(' | ')
                cur['src'].append((bits[0].strip(), bits[1].strip() if len(bits) > 1 else ''))
        elif ln.strip():
            sys.exit('Stray line in %s: %s' % (cur['id'] if cur else '?', ln))
    return mods


def check(mods):
    for m in mods:
        assert m['lead'] and m['obj'] and m['body'] and m['case'] and m['src'] and m['reflect'], m['id']
        assert len(m['quiz']) >= 4, m['id']
        for q in m['quiz']:
            assert q['c'] is not None and len(q['opts']) == 4 and q['exp'], (m['id'], q['q'])
        c = m['case']
        assert c['story'] and c['ask'] and c['disc'], m['id']


def module_html(m, k, mods):
    n = len(mods)
    prev = '<a href="#m-%s">Previous</a>' % mods[k - 1]['id'] if k else ''
    nxt = '<a href="#m-%s">Next</a>' % mods[k + 1]['id'] if k < n - 1 else ''
    c = m['case']
    case = ('<section class="case"><h3>Case: %s</h3>%s%s<details><summary>Show discussion</summary><div class="d">%s</div></details></section>' % (
        inline(c['title']),
        ''.join('<p>%s</p>' % inline(p) for p in c['story']),
        ''.join('<p class="ask">%s</p>' % inline(p) for p in c['ask']),
        ''.join('<p>%s</p>' % inline(p) for p in c['disc'])))
    qs = []
    for qi, q in enumerate(m['quiz']):
        opts = ''.join('<button type="button" class="opt"><span>%s<span class="tag"></span></span></button>' % inline(o) for o in q['opts'])
        qs.append('<div class="q" data-n="%d" data-c="%d"><p class="qt">%d. %s</p><div class="opts">%s</div>'
                  '<div class="exp" hidden><b class="verdict"></b>%s</div></div>' % (qi, q['c'], qi + 1, inline(q['q']), opts, inline(q['exp'])))
    quiz = ('<section class="quiz"><h3>Self-test</h3>%s<p class="score" aria-live="polite"></p>'
            '<button type="button" class="btn ghost reset" hidden>Clear my answers</button></section>' % ''.join(qs))
    src = '<section class="src"><h3>Sources</h3><ul>%s</ul></section>' % ''.join(
        '<li>%s%s</li>' % (inline(s), ' <span class="n">%s</span>' % fmt(note) if note else '') for s, note in m['src'])
    reflect = ('<section class="reflect"><h3>Reflection</h3><p>%s</p>'
               '<textarea id="note-%s" aria-label="Your reflection on this module" placeholder="Your notes for appraisal"></textarea></section>' % (inline(m['reflect']), m['id']))
    return '''<article class="view module" id="m-%(id)s" data-id="%(id)s" data-mins="%(mins)d" data-title="%(tattr)s"><div class="wrap">
<p class="eyebrow">Module %(num)d of %(n)d · %(part)s</p>
<h2>%(title)s</h2>
<p class="lead">%(lead)s</p>
<p class="meta">About %(mins)d minutes · Guidance checked December 2026</p>
<section class="obj"><h3>Learning objectives</h3><ul>%(obj)s</ul></section>
%(body)s
%(case)s
%(quiz)s
%(src)s
%(reflect)s
<div class="done-row"><button type="button" class="btn done">Mark module complete</button><span class="note donemsg" aria-live="polite"></span></div>
<nav class="pn" aria-label="Module navigation"><span>%(prev)s</span><span><a href="#modules">All modules</a></span><span>%(nxt)s</span></nav>
</div></article>''' % dict(id=m['id'], mins=m['mins'], tattr=html.escape(m['title'], quote=True), num=k + 1, n=n, part=fmt(m['part']),
                           title=inline(m['title']), lead=inline(m['lead']), obj=''.join('<li>%s</li>' % inline(o) for o in m['obj']),
                           body=render_blocks(m['body']), case=case, quiz=quiz, src=src, reflect=reflect, prev=prev, nxt=nxt)


def home_html(mods):
    out, part = [], None
    for k, m in enumerate(mods):
        if m['part'] != part:
            if part is not None:
                out.append('</div>')
            part = m['part']
            out.append('<div class="part"><h2>%s</h2>' % fmt(part))
        out.append('<a class="row" href="#m-%s"><span class="num">%d</span><span class="t">%s<span class="m">%d minutes</span></span>'
                   '<span class="chip" id="chip-%s"></span></a>' % (m['id'], k + 1, fmt(m['title']), m['mins'], m['id']))
    out.append('</div>')
    return '\n'.join(out)


def main():
    mods = []
    for f in sorted((ROOT / 'content').glob('*.txt')):
        mods += parse(f.read_text(encoding='utf-8'))
    check(mods)
    total = sum(m['mins'] for m in mods)
    hours = '%d hours %d minutes' % divmod(total, 60)
    page = (ROOT / 'template.html').read_text(encoding='utf-8')
    page = (page.replace('{{NMODS}}', str(len(mods))).replace('{{HOURS}}', hours)
            .replace('{{HOME}}', home_html(mods))
            .replace('{{MODULES}}', '\n'.join(module_html(m, k, mods) for k, m in enumerate(mods))))
    assert '{{' not in page
    (ROOT / 'docs').mkdir(exist_ok=True)
    (ROOT / 'docs' / 'index.html').write_text(page, encoding='utf-8')
    (ROOT / 'docs' / '.nojekyll').write_text('', encoding='utf-8')
    words = sum(len(re.sub(r'<[^>]+>', ' ', module_html(m, k, mods)).split()) for k, m in enumerate(mods))
    links = sorted(set(u for f in (ROOT / 'content').glob('*.txt') for _, u in LINK.findall(f.read_text(encoding='utf-8'))))
    print('modules', len(mods), 'minutes', total, 'questions', sum(len(m['quiz']) for m in mods), 'words', words, 'bytes', len(page.encode()))
    print('\n'.join(links))


if __name__ == '__main__':
    main()
