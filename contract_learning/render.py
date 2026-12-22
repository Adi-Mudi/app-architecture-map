"""Contract learning: turns contract_learning.yaml into index.html, both in this folder only.

Two animated flowcharts drawn the way the site's Architecture and Research architecture tabs draw theirs: an SVG with
coloured boxes, coloured lines with arrowheads, a dot moving along every line and a key. Shapes follow
ISO 5807 practice (rounded start and end, rectangles for steps, a diamond for the choice) and the flow runs top to bottom.
In Flowchart 1 each level after level 0, and in Flowchart 2 every step, sits in a dashed outer box for its level.
Only one of the three types is chosen at a time: each loop follows one type, the other two are dimmed, then the next loop
switches to the next type (ask and answer, notification, dataset). Under the types, the widely used standards of the
chosen type are listed with links, and level 2 shows where each part lives in that type's main standard.
The boxes light up in order on a loop, with no buttons. Run: python3 contract_learning/render.py   (needs PyYAML).
Nothing outside this folder uses this file.
"""
import html
import os
import textwrap

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, 'contract_learning.yaml')
E = html.escape
W = 440                      # chart width
BX, BW = 50, 340             # step boxes
GAP = 34                     # room for a line between boxes

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0a0d18);--ink:light-dark(#111318,#eef0f6);--mute:light-dark(#555b66,#a3a9b6)}
body{font-family:system-ui,sans-serif;max-width:760px;margin:1.5em auto;padding:0 12px;line-height:1.4;background:var(--bg);color:var(--ink)}
.mute{color:var(--mute)}.flow-card{border:1.5px solid var(--mute);border-radius:10px;padding:12px 14px;margin:18px 0 26px}
.flow-card>h2{margin:4px 0}
svg.lc{width:100%;height:auto;display:block;font-family:inherit}
svg.lc text{fill:var(--ink);text-anchor:middle}svg.lc text.t{font-weight:700;font-size:14px}svg.lc text.s{font-size:12px;fill:var(--mute)}
svg.lc text.d{font-size:12px}svg.lc text.lv{font-size:11px;font-weight:700;fill:var(--c)}svg.lc a text{fill:var(--c);text-decoration:underline}
svg.lc .bx{fill:color-mix(in srgb,var(--c) 13%,var(--bg));stroke:var(--c);stroke-width:2}
svg.lc .ln{fill:none;stroke:var(--c);stroke-width:2.5}svg.lc .ah,svg.lc .dot{fill:var(--c)}
svg.lc .bx{transition:fill .5s,stroke-width .5s}svg.lc [data-br]{transition:opacity .5s}svg.lc [data-br].off{opacity:.15}svg.lc g.off .dot{visibility:hidden}
svg.lc [data-v].hide{display:none}svg.lc text.l{text-anchor:start}svg.lc text.r{text-anchor:end}svg.lc tspan.b{font-weight:700}
svg.lc text.kw{fill:var(--c);font-size:15px;font-weight:800}
svg.lc text.pick{font-weight:700;font-size:13px;text-anchor:end}svg.lc g.on .bx{stroke-width:4;fill:color-mix(in srgb,var(--c) 38%,var(--bg))}
.fc-key{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:13px;margin:8px 0}.fc-key span{display:inline-flex;align-items:center;gap:6px}
.fc-key i{display:inline-block;width:28px;height:4px;border-radius:2px;background:var(--c)}
.fc-key i.sh{height:14px;border:2px solid var(--mute);background:none}.fc-key i.r{border-radius:8px}.fc-key i.p{border-radius:99px}
.fc-key i.dm{width:14px;height:14px;transform:rotate(45deg);border:2px solid var(--mute);background:none;border-radius:0}
svg.lc .grp{fill:color-mix(in srgb,var(--c) 5%,var(--bg));stroke:var(--c);stroke-width:1.8;stroke-dasharray:7 4}
svg.lc text.gl{font-weight:700;font-size:13px;fill:var(--c);text-anchor:start}svg.lc text.gs{font-size:12px;fill:var(--mute);text-anchor:start}
.fc-key i.gb{height:14px;border:2px dashed var(--mute);background:none;border-radius:4px}
@media (prefers-reduced-motion: reduce){svg.lc .dot{display:none}}
"""

JS = """<script>document.querySelectorAll('.flow-card').forEach(function(c){var gs=c.querySelectorAll('g[data-k]'),max=0,k=0,loop=-1,seq=[];
var sws=[];c.querySelectorAll('text.pick').forEach(function(p){if(!sws.some(function(s){return s.sw===p.dataset.sw}))sws.push({sw:p.dataset.sw,n:p.dataset.names.split('|')})});
/* one choice changes per loop: the last choice steps through its paths, then the one before it moves on (snake order) */
seq=[[]];sws.forEach(function(s){var out=[];seq.forEach(function(st,i){var ord=s.n.map(function(_,j){return j});if(i%2)ord.reverse();ord.forEach(function(j){out.push(st.concat([j]))})});seq=out});
gs.forEach(function(g){max=Math.max(max,+g.dataset.k)});
function pick(){loop=(loop+1)%seq.length;sws.forEach(function(s,i){var t=s.sw+'-'+seq[loop][i];
c.querySelectorAll('[data-br^="'+s.sw+'-"]').forEach(function(b){b.classList.toggle('off',b.dataset.br!==t)});
c.querySelectorAll('[data-v^="'+s.sw+'-"]').forEach(function(v){v.classList.toggle('hide',v.dataset.v!==t)});
c.querySelectorAll('text.pick[data-sw="'+s.sw+'"]').forEach(function(p){p.textContent='Chosen now: '+s.n[seq[loop][i]]})})}
function step(){if(k>=max){k=0}if(k===0)pick();k++;gs.forEach(function(g){g.classList.toggle('on',+g.dataset.k===k)})}
step();setInterval(step,1500)});</script>"""


def lessons():
    with open(SOURCE, encoding='utf-8') as fh:
        return yaml.safe_load(fh)


def problems():
    """Each chart has a title, a start, an end and nodes; each node is a step (name, tech, detail) or a choice with
    branches; every source is an https link."""
    bad, d = [], lessons()
    for ch in d.get('charts') or []:
        for k in ('id', 'title', 'start', 'end', 'nodes'):
            if not ch.get(k): bad.append(f"chart {ch.get('id')}: no {k}")
        for nd in ch.get('nodes') or []:
            items = nd.get('branches') if nd.get('decision') else [nd]
            if nd.get('decision') and len(items or []) < 2: bad.append(f"{ch.get('id')}: a choice with fewer than two branches")
            for it in items or []:
                if not it.get('name'): bad.append(f"{ch.get('id')}: a box with no name")
                for v in (it.get('by_type') or [it]) + (it.get('standards') or []):
                    for k in (('name', 'note') if 'note' in v or 'main' in v else ('tech', 'detail')):
                        if not v.get(k): bad.append(f"{ch.get('id')} {it.get('name')}: no {k}")
                    srcs = v.get('source') if isinstance(v.get('source'), list) else [v.get('source')] if v.get('source') else []
                    if any(not str(u).startswith('https://') for u in srcs): bad.append(f"{ch.get('id')}: source not https")
                if it.get('by_type') and len(it['by_type']) != 3: bad.append(f"{ch.get('id')} {it['name']}: by_type needs the three types")
                if it.get('standards') is not None and not all(sd.get('source') for sd in it['standards']):
                    bad.append(f"{ch.get('id')} {it['name']}: a standard with no source")
    for c in d.get('conventions') or []:
        if not str(c.get('source', '')).startswith('https://'): bad.append('a convention with no https source')
    return bad


def colour(it, level=''):
    """The colour of a box: the three types by name, otherwise by its level or step."""
    c = lessons()['colours']; n, lv = it.get('name', ''), level
    if it.get('colour'): return c[it['colour']]
    if n == 'Ask and answer': return c['ask']
    if n == 'Notification': return c['notify']
    if n == 'Dataset': return c['dataset']
    if lv.startswith('Level 0') or lv == 'Step 1': return c['talk']
    if lv.startswith('Level 2') or lv in ('Step 3', 'Step 4', 'Step 5', 'Step 6'): return c['parts']
    if lv.startswith('Level 3') or lv == 'Step 7': return c['testing']
    if lv in ('Step 8', 'Step 9', 'Step 10', 'Step 11', 'Step 12'): return c['release']   # only used outside groups
    return c['start_end']


def links(src, cx, y, per_row=3):
    """One 'Source' link, or 'Source 1', 'Source 2' ... side by side (per_row to a line) when a step rests on more pages."""
    srcs = src if isinstance(src, list) else [src]
    if len(srcs) == 1:
        return f'<a href="{E(srcs[0])}" target="_blank"><text class="s" x="{cx}" y="{y}">Source</text></a>'
    out = []
    for i, u in enumerate(srcs):
        row, col = divmod(i, per_row)
        n = min(per_row, len(srcs) - row * per_row)
        out.append(f'<a href="{E(u)}" target="_blank"><text class="s" x="{cx - 35 * (n - 1) + 70 * col}" y="{y + 16 * row}">Source {i + 1}</text></a>')
    return ''.join(out)


def link_rows(src, per_row=3):
    return 0 if not src else -(-len(src if isinstance(src, list) else [src]) // per_row)


class Chart:
    def __init__(self, cid):
        self.cid, self.parts, self.lines, self.groups, self.n = cid, [], [], [], 0
        self.t = 't'                  # class of a box's main words; 't kw' makes them coloured keywords

    def line(self, d, col, br=None, ah=True):
        """A line with its arrowhead and a dot that moves along it, as on the site's tabs."""
        self.n += 1
        pid = f'{self.cid}-p{self.n}'
        x2, y2 = [float(v) for v in __import__('re').findall(r'-?\d+(?:\.\d+)?', d)[-2:]]
        self.lines.append(f'<g style="--c:{col}"' + ('' if br is None else f' data-br="{br}"') + f'><path id="{pid}" class="ln" d="{d}"/>'
                          + (f'<path class="ah" d="M{x2 - 6},{y2 - 9} L{x2 + 6},{y2 - 9} L{x2},{y2} z"/>' if ah else '') +
                          f'<circle class="dot" r="5"><animateMotion dur="1.5s" begin="{self.n * 0.3:.1f}s" repeatCount="indefinite">'
                          f'<mpath href="#{pid}" xlink:href="#{pid}"/></animateMotion></circle></g>')

    def pill(self, y, text, k, col):
        """A rounded start or end box, as wide as its words need (wrapped onto two lines if long). Returns its height."""
        lines = textwrap.wrap(text, 46)
        w = min(W - 40, max(180, 8 * max(len(t) for t in lines) + 36))
        h = 14 + 18 * len(lines)
        self.parts.append(f'<g data-k="{k}" style="--c:{col}"><rect class="bx" x="{220 - w / 2}" y="{y}" width="{w}" height="{h}" rx="18"/>'
                          + ''.join(f'<text class="t" x="220" y="{y + 23 + 18 * i}">{E(t)}</text>' for i, t in enumerate(lines)) + '</g>')
        return h

    def text_box(self, x, y, w, it, k, col, level='', width_chars=44, br=None):
        """A rounded step box: level, name, technical name, wrapped detail, source link. Returns its height."""
        rows = []
        if level: rows.append(('lv', level))
        rows += ([(self.t, ln) for ln in textwrap.wrap(it['name'], max(16, width_chars - 8))] + [('s', ln) for ln in textwrap.wrap(it['tech'], width_chars)]
                 + [('d', ln) for ln in textwrap.wrap(it['detail'], width_chars)])
        pr = 2 if w < 200 else 3
        h = 12 + 17 * len(rows) + 16 * link_rows(it.get('source'), pr)
        out = [f'<g data-k="{k}"' + ('' if br is None else f' data-br="{br}"') + f' style="--c:{col}"><rect class="bx" x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/>']
        ty = y + 20
        for cls, t in rows:
            out.append(f'<text class="{cls}" x="{x + w / 2}" y="{ty}">{E(t)}</text>'); ty += 17
        if it.get('source'):
            out.append(links(it['source'], x + w / 2, ty, pr))
        out.append('</g>')
        self.parts.append(''.join(out))
        return h

    def variant_box(self, x, y, w, it, k, col, level=''):
        """A step box whose technical name and detail follow the chosen type: one variant per type, only one shown."""
        common = ([('lv', level)] if level else []) + [(self.t, ln) for ln in textwrap.wrap(it['name'], 36)]
        vrows = [[('s', ln) for ln in textwrap.wrap(v['tech'], 44)] + [('d', ln) for ln in textwrap.wrap(v['detail'], 44)]
                 for v in it['by_type']]
        h = 12 + 17 * len(common) + max(17 * len(r) + 16 * link_rows(v.get('source')) for r, v in zip(vrows, it['by_type']))
        out = [f'<g data-k="{k}" style="--c:{col}"><rect class="bx" x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/>']
        ty = y + 20
        for cls, t in common:
            out.append(f'<text class="{cls}" x="{x + w / 2}" y="{ty}">{E(t)}</text>'); ty += 17
        for i, (rows, v) in enumerate(zip(vrows, it['by_type'])):
            vy = ty
            out.append(f'<g data-v="type-{i}"' + (' class="hide"' if i else '') + '>')
            for cls, t in rows:
                out.append(f'<text class="{cls}" x="{x + w / 2}" y="{vy}">{E(t)}</text>'); vy += 17
            if v.get('source'):
                out.append(links(v['source'], x + w / 2, vy))
            out.append('</g>')
        out.append('</g>')
        self.parts.append(''.join(out))
        return h

    def standards_box(self, x, y, w, branches, k, col, types_source):
        """Under the three types: the widely used standards of the chosen type, main one marked, each with its link."""
        n = max(len(br['standards']) for br in branches)
        h = 12 + 17 * 2 + 36 * n + 4
        out = [f'<g data-k="{k}" style="--c:{col}"><rect class="bx" x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/>'
               f'<text class="s l" x="{x + 12}" y="{y + 37}">Three main types, each with a few widely used standards.</text>'
               f'<a href="{E(types_source)}" target="_blank"><text class="s r" x="{x + w - 12}" y="{y + 37}">Source</text></a>']
        for i, br in enumerate(branches):
            out.append(f'<g data-v="type-{i}"' + (' class="hide"' if i else '') + '>'
                       f'<text class="t l" x="{x + 12}" y="{y + 20}">Widely used for {E(br["name"].lower())}</text>')
            ty = y + 62
            for sd in br['standards']:
                out.append(f'<text class="d l" x="{x + 12}" y="{ty}"><tspan class="b">{E(sd["name"])}</tspan>'
                           + (' (main)' if sd.get('main') else '') + '</text>'
                           f'<a href="{E(sd["source"])}" target="_blank"><text class="s r" x="{x + w - 12}" y="{ty}">Source</text></a>'
                           f'<text class="s l" x="{x + 12}" y="{ty + 16}">{E(sd["note"])}</text>')
                ty += 36
            out.append('</g>')
        out.append('</g>')
        self.parts.append(''.join(out))
        return h


def chart(ch, colours, types_source=''):
    """Boxes run top to bottom. Nodes whose level matches one of the chart's groups sit together in one labelled,
    dashed outer box (as the site's tabs group their blocks); one arrow runs into each group and one out of it."""
    c, k, y = Chart(ch['id']), 1, 10
    if ch.get('keywords'): c.t = 't kw'   # Diva 22 Dec: each step's action words highlighted in their level's colour
    se = colours['start_end']
    groups = {lv: g for g in ch.get('groups') or [] for lv in g['levels']}
    gname = lambda nd: groups[nd.get('level', '').split(',')[0]]['label'] if nd.get('level', '').split(',')[0] in groups else None
    glabel = {g['label']: g for g in ch.get('groups') or []}
    y += c.pill(y, ch['start'], 1, se)
    open_g, g_top, prev_dec = None, 0, False

    def close_group(bottom):
        g = glabel[open_g]; gc = colours[g['colour']]
        c.groups.append(f'<g style="--c:{gc}"><rect class="grp" x="2" y="{g_top}" width="{W - 4}" height="{bottom - g_top}" rx="12"/>'
                        f'<text class="gl" x="14" y="{g_top + 18}">{E(g["label"])} · {E(g["name"])}</text>'
                        f'<text class="gs" x="14" y="{g_top + 34}">{E(g["tech"])}</text></g>')

    for nd in ch['nodes']:
        k += 1
        grp = gname(nd)
        if open_g and grp != open_g:                     # leave the group: close its box
            y += 10
            close_group(y)
            open_g, prev_dec = None, False
        if grp and grp != open_g:                        # enter a new group: one arrow to its top edge, then its label
            gc = colours[glabel[grp]['colour']]
            c.line(f'M220 {y} L220 {y + GAP - 2}', gc)
            y += GAP
            open_g, g_top = grp, y
            y += 44
            first_in_group = True
        else:
            first_in_group = False
        if nd.get('decision'):
            col = colours['choice']
            if not first_in_group:
                c.line(f'M220 {y} L220 {y + GAP - 2}', col)
                y += GAP
            sw = nd.get('switch', 'type')
            names = '|'.join(br['name'] for br in nd['branches'])
            c.parts.append(f'<text class="pick" x="220" y="{y + 14}" style="text-anchor:middle" data-sw="{sw}" data-names="{E(names)}">'
                           f'Chosen now: {E(nd["branches"][0]["name"])}</text>')    # its own line above the diamond
            y += 24
            words = textwrap.wrap(nd['decision'], 16)
            c.parts.append(f'<g data-k="{k}" style="--c:{col}">'
                           f'<polygon class="bx" points="220,{y} 320,{y + 60} 220,{y + 120} 120,{y + 60}"/>'
                           + ('' if grp else f'<text class="lv" x="330" y="{y + 14}" style="text-anchor:start">{E(nd.get("level", ""))}</text>')
                           + ''.join(f'<text class="{c.t}" x="220" y="{y + 56 - 8 * (len(words) - 1) + 17 * i}">{E(w)}</text>' for i, w in enumerate(words))
                           + '</g>')
            top, bw = y + 120, 136
            xs = ((8, 152, 296) if grp else (4, 152, 300)) if len(nd['branches']) == 3 else (74, 230)
            by = top + GAP + 8
            hs = []
            for bi, (bx, br) in enumerate(zip(xs, nd['branches'])):
                bc = colour(br)
                c.line(f'M220 {top} L220 {top + 14} L{bx + bw / 2} {top + 14} L{bx + bw / 2} {by - 2}', bc, f'{sw}-{bi}')
                hs.append(c.text_box(bx, by, bw, br, k, bc, width_chars=19, br=f'{sw}-{bi}'))
            y = by + max(hs)
            if nd['branches'][0].get('standards'):        # each branch leads down into its own list of standards
                sy = y + 24
                for bi, (bx, br) in enumerate(zip(xs, nd['branches'])):
                    c.line(f'M{bx + bw / 2} {by + hs[bi]} L{bx + bw / 2} {sy - 2}', colour(br), f'{sw}-{bi}')
                y = sy + c.standards_box(12, sy, W - 24, nd['branches'], k, col, types_source)
            elif grp:                                     # inside a group the branches join again at the group's bottom edge
                for bi, (bx, br) in enumerate(zip(xs, nd['branches'])):
                    c.line(f'M{bx + bw / 2} {by + hs[bi]} L{bx + bw / 2} {y + 14} L220 {y + 14} L220 {y + 24}', colour(br), f'{sw}-{bi}', ah=False)
                y += 14
            if not grp:                                   # outside a group the branches join again before the next box
                for bx, br in zip(xs, nd['branches']):
                    c.line(f'M{bx + bw / 2} {by + max(hs)} L{bx + bw / 2} {y + 14} L220 {y + 14} L220 {y + GAP - 2}', colour(br))
                y += GAP
            prev_dec = True
            continue
        col = colours[glabel[grp]['colour']] if grp else colour(nd, nd.get('level', ''))
        if grp:
            if not first_in_group:
                y += 10                                   # parts of one group: side by side in meaning, no arrow between
        elif k == 2 or not prev_dec:                      # after a choice the branch lines arrive here
            c.line(f'M220 {y} L220 {y + GAP - 2}', col)
            y += GAP
        prev_dec = False
        if nd.get('by_type'):
            y += c.variant_box(BX, y, BW, nd, k, col, nd.get('level', ''))
        else:
            y += c.text_box(BX, y, BW, nd, k, col, nd.get('level', ''))
    if open_g:
        y += 10
        close_group(y)
    k += 1
    c.line(f'M220 {y} L220 {y + GAP - 2}', se)
    y += GAP
    y += c.pill(y, ch['end'], k, se) + 10
    svg = (f'<svg class="lc" viewBox="0 0 {W} {y}" role="img" aria-label="{E(ch["title"])}" xmlns="http://www.w3.org/2000/svg" '
           f'xmlns:xlink="http://www.w3.org/1999/xlink">' + ''.join(c.groups) + ''.join(c.lines) + ''.join(c.parts) + '</svg>')
    sw = lambda col, t: f'<span style="--c:{col}"><i></i>{t}</span>'
    key = ('<div class="fc-key"><span><i class="sh p"></i>start and end</span><span><i class="sh r"></i>a step</span>'
           '<span><i class="dm"></i>a choice</span>'
           + ('<span><i class="gb"></i>a group</span>' if ch.get('groups') else '')
           + sw(colours['talk'], 'parts talking') + sw(colours['ask'], 'ask and answer') + sw(colours['notify'], 'notification')
           + sw(colours['dataset'], 'dataset') + sw(colours['parts'], 'the four parts') + sw(colours['testing'], 'testing')
           + (sw(colours['unit'], 'what one contract covers') if any(g['colour'] == 'unit' for g in ch.get('groups') or []) else '')
           + (sw(colours['company'], 'next level') if any(g['colour'] == 'company' for g in ch.get('groups') or []) else '')
           + (sw(colours['release'], 'versioning') if any(g['colour'] == 'release' for g in ch.get('groups') or []) else '') + '</div>')
    return (f'<section class="flow-card" id="{E(ch["id"])}"><h2>{E(ch["title"])}</h2>'
            f'<p class="mute">{E(ch.get("intro", ""))} Read top to bottom. The boxes light up one after another and the dots flow along the arrows. Each choice shows one path at a time, with the others dimmed; each loop switches to the next one.</p>{key}{svg}' + (f'<p class="mute">{E(ch["footnote"])} ' + ' '.join(f'<a href="{E(u)}">Source {i + 1}</a>' for i, u in enumerate(ch.get('footnote_sources') or [])) + '</p>' if ch.get('footnote') else '') + '</section>')


def body():
    d = lessons()
    conv = '<ul>' + ''.join(f'<li>{E(c["text"])} <a href="{E(c["source"])}">Source</a></li>' for c in d.get('conventions') or []) + '</ul>'
    return (f'<style>{CSS}</style><p class="mute">Started {E(d["started"])}. Plain words first in each box, the technical name '
            f'under them, then one line of detail.</p>' + ''.join(chart(ch, d['colours'], d.get('types_source', '')) for ch in d['charts'])
            + '<h2>How these charts are drawn</h2>' + conv + JS)


if __name__ == '__main__':
    d = lessons()
    page = ('<!DOCTYPE html>\n<html lang="en">\n<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, '
            'initial-scale=1"><title>' + E(d['title']) + '</title></head>\n<body>\n<h1>' + E(d['title']) + '</h1>\n' + body()
            + '\n</body>\n</html>\n')
    with open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8') as fh:
        fh.write(page)
