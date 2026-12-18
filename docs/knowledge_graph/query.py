#!/usr/bin/env python3
"""
Query the Isca knowledge graph (graph.json) without loading it into an LLM context.

    python3 docs/knowledge_graph/query.py find <name>            # any node whose name matches (regex, case-insens.)
    python3 docs/knowledge_graph/query.py info <name>            # details of a procedure/module/namelist/diag field
    python3 docs/knowledge_graph/query.py callers <proc> [-d N]  # who calls it (N levels up, default 1)
    python3 docs/knowledge_graph/query.py callees <proc> [-d N]  # what it calls (N levels down)
    python3 docs/knowledge_graph/query.py uses <module>          # modules it uses (+ only lists)
    python3 docs/knowledge_graph/query.py usedby <module>        # modules/procedures that use it
    python3 docs/knowledge_graph/query.py nml <var-or-group>     # namelist variable/group lookup (defaults, owner)
    python3 docs/knowledge_graph/query.py diag <field>           # diagnostic field lookup (module arg, data sent)
    python3 docs/knowledge_graph/query.py build <build>          # modules compiled in a build (isca, grey, dry, ...)
    python3 docs/knowledge_graph/query.py path <procA> <procB>   # shortest call path A -> ... -> B

Names are matched case-insensitively. Qualify with module to disambiguate: `idealized_moist_phys_mod::idealized_moist_phys`.
Add --build <name> to callers/callees/path to keep only code compiled into that build.
callers/callees hide ubiquitous utility calls (error_mesg, send_data, mpp_pe, ...) unless --all is given;
with --all, generic interfaces are also expanded to their specific procedures.
"""
import json
import os
import signal
import re
import sys
from collections import defaultdict, deque

signal.signal(signal.SIGPIPE, signal.SIG_DFL)
HERE = os.path.dirname(os.path.abspath(__file__))


def load():
    gp = os.path.join(HERE, 'graph.json')
    if not os.path.exists(gp):
        # graph.json is a generated artefact; build it on demand (about 10 s, standard library only)
        sys.stderr.write('graph.json not found: running build_graph.py first...\n')
        import subprocess
        subprocess.check_call([sys.executable, os.path.join(HERE, 'build_graph.py')], stdout=sys.stderr)
    g = json.load(open(gp))
    N = {n['id']: n for n in g['nodes']}
    out_e, in_e = defaultdict(list), defaultdict(list)
    for e in g['edges']:
        out_e[e['src']].append(e)
        in_e[e['dst']].append(e)
    return g, N, out_e, in_e


g, N, OUT, IN = load()
PROC_KINDS = ('subroutine', 'function', 'generic', 'program', 'module', 'external', 'typebound')


def loc(n):
    if n.get('file'):
        return 'src/%s:%s' % (n['file'], n.get('line', ''))
    return ''


def label(nid):
    n = N.get(nid, {'name': nid, 'kind': '?'})
    mod = n.get('module')
    nm = ('%s::%s' % (mod, n['name'])) if mod and n['kind'] in ('subroutine', 'function', 'generic') else n['name']
    return '%-55s %-10s %s' % (nm, n['kind'], loc(n))


def resolve(name, kinds=PROC_KINDS):
    name = name.lower()
    if '::' in name:
        mod, nm = name.rsplit('::', 1)
        hits = [n for n in g['nodes'] if n['kind'] in kinds and n['name'].lower() == nm
                and (n.get('module') or '').lower() == mod]
    else:
        hits = [n for n in g['nodes'] if n['kind'] in kinds and n['name'].lower() == name]
    if not hits:
        sys.exit('no node named %r (try: query.py find %s)' % (name, name))
    return hits


def in_build(nid, build):
    if not build:
        return True
    n = N.get(nid, {})
    f = n.get('file')
    if not f:
        return True
    fn = N.get('file:' + f, {})
    return build in (fn.get('builds') or []) or fn.get('include_only')


def expand(nid):
    """generic -> its specifics (so callers of a specific include callers of the generic)."""
    res = [nid]
    for e in IN[nid]:
        if e['type'] == 'specific':
            res.append(e['src'])
    return res


UTIL = re.compile(r'^(error_mesg|mpp_error|send_data|write_version_number|check_nml_error|'
                  r'mpp_pe|mpp_root_pe|mpp_npes|stdlog|stdout|file_exist|open_namelist_file|close_file|'
                  r'mpp_clock_(begin|end|id)|uppercase|lowercase|string|trim|register_diag_field|'
                  r'register_static_field|fms_error_handler)$', re.I)


def walk(start_ids, direction, depth, build, show_all):
    """Print a depth-first call tree. Calls are grouped per target (all call lines listed) in source order.
    A node already expanded earlier is marked '(expanded above)'."""
    expanded = set()

    def rec(nid, d):
        if d >= depth:
            return
        if direction == 'up':
            es = [e for t in expand(nid) for e in IN[t] if e['type'] == 'calls']
            key = lambda e: e['src']
        else:
            es = [e for e in OUT[nid] if e['type'] == 'calls']
            key = lambda e: e['dst']
        groups = {}
        for e in sorted(es, key=lambda e: (e.get('file') or '', e['line'])):
            other = key(e)
            if not in_build(other, build):
                continue
            if not show_all and UTIL.match(N.get(other, {}).get('name', '')):
                continue
            groups.setdefault(other, []).append(e)
        for other, gl in groups.items():
            cpps = set(e.get('cpp') for e in gl)
            if len(cpps) == 1:  # same condition on every call line
                lines = ','.join(str(e['line']) for e in gl[:8]) + (',...' if len(gl) > 8 else '')
                c0 = cpps.pop()
                cpp = (' [cpp: %s]' % c0) if c0 else ''
            else:               # per-line conditions
                lines = ','.join(str(e['line']) + ('[%s]' % e['cpp'] if e.get('cpp') else '') for e in gl[:8]) + (',...' if len(gl) > 8 else '')
                cpp = ''
            again = other in expanded and d + 1 < depth
            print('  ' * (d + 1) + label(other) + '  (at src/%s:%s)%s%s' % (
                gl[0].get('file'), lines, cpp, '  (expanded above)' if again else ''))
            nxt = [other]
            if N.get(other, {}).get('kind') == 'generic' and direction == 'down':
                specs = [s['dst'] for s in OUT[other] if s['type'] == 'specific']
                if show_all:
                    for sp in specs:
                        print('  ' * (d + 2) + '-> specific ' + label(sp))
                nxt += specs
            if not again:
                expanded.add(other)
                for x in nxt:
                    rec(x, d + 1)

    for s in start_ids:
        expanded.add(s)
        rec(s, 0)


def cmd_find(pat):
    r = re.compile(pat, re.I)
    for n in g['nodes']:
        if r.search(n.get('name') or ''):
            print(label(n['id']))


def cmd_info(name):
    hits = [n for n in g['nodes'] if (n.get('name') or '').lower() == name.lower().split('::')[-1]]
    if '::' in name:
        mod = name.lower().rsplit('::', 1)[0]
        hits = [n for n in hits if (n.get('module') or n.get('name') or '').lower() == mod or n['kind'] == 'module']
    for n in hits:
        d = dict(n)
        if d.get('public_variables') and len(d['public_variables']) > 30:
            d['public_variables'] = '%d entries (see generated/modules page)' % len(d['public_variables'])
        print(json.dumps(d, indent=1)[:6000])
        print('-' * 60)


def cmd_uses(name):
    for n in resolve(name, ('module', 'program')):
        print(label(n['id']))
        for e in OUT[n['id']]:
            if e['type'] == 'uses':
                only = ', '.join(e['only']) if e['only'] is not None else '(all)'
                print('   uses %-30s only: %s%s' % (N[e['dst']]['name'], only, ('  [cpp %s]' % e['cpp']) if e.get('cpp') else ''))
        for c in OUT[n['id']]:
            if c['type'] == 'contains':
                for e in OUT[c['dst']]:
                    if e['type'] == 'uses':
                        print('   (in %s) uses %s only: %s' % (N[c['dst']]['name'], N[e['dst']]['name'],
                                                            ', '.join(e['only']) if e['only'] is not None else '(all)'))


def cmd_usedby(name):
    for n in resolve(name, ('module',)):
        print(label(n['id']))
        for e in IN[n['id']]:
            if e['type'] == 'uses':
                only = ', '.join(e['only']) if e['only'] is not None else '(all)'
                print('   ' + label(e['src']) + '  only: ' + only)


def cmd_nml(name):
    name = name.lower()
    for n in g['indexes']['namelists']:
        if n['group'].lower() == name:
            print('&%s  (module %s, src/%s:%s)' % (n['group'], n['module'], n['file'], n['line']))
            for v in n['variables']:
                print('   %-35s %-25s default=%s' % (v['name'], v['type'] + ''.join(v['dims']), v['default']))
        else:
            for v in n['variables']:
                if v['name'].lower() == name:
                    print('%s in &%s (module %s, src/%s:%s) type=%s default=%s' % (
                        v['name'], n['group'], n['module'], n['file'], n['line'], v['type'], v['default']))


def cmd_diag(name):
    r = re.compile(name, re.I)
    for n in g['nodes']:
        if n['kind'] == 'diag_field' and r.search(n['name'] or ''):
            print('diag_table: ("%s", "%s")  [Fortran module %s, arg %s] long_name=%r units=%r  src/%s:%s' % (
                n.get('diag_module') or '?', n['name'], n['module'], n.get('module_arg'), n.get('long_name'),
                n.get('units'), n['file'], n['line']))
            for s in n.get('sent_data', []):
                print('     send_data(%s) in %s  src/%s:%s' % (s['data'], s['procedure'], s['file'], s['line']))


def cmd_build(b):
    if b not in g['meta']['builds']:
        sys.exit('builds: ' + ', '.join(g['meta']['builds']))
    print(json.dumps(g['meta']['builds'][b], indent=1))
    for n in g['nodes']:
        if n['kind'] in ('module', 'program') and b in (n.get('builds') or []):
            print('  %-35s src/%s' % (n['name'], n['file']))


def cmd_path(a, b, build):
    A = [n['id'] for n in resolve(a)]
    B = set(n['id'] for n in resolve(b))
    for t in list(B):
        B.update(e['src'] for e in IN[t] if e['type'] == 'specific')
    prev = {s: None for s in A}
    q = deque(A)
    while q:
        x = q.popleft()
        if x in B:
            path = []
            while x:
                path.append(x)
                x = prev[x]
            for p in reversed(path):
                print(label(p))
            return
        nxt = [e['dst'] for e in OUT[x] if e['type'] == 'calls']
        nxt += [e['dst'] for e in OUT[x] if e['type'] == 'specific']
        for y in nxt:
            if y not in prev and in_build(y, build):
                prev[y] = x
                q.append(y)
    print('no call path found')


def main(argv):
    if len(argv) < 2 or argv[0] in ('-h', '--help'):
        print(__doc__)
        return
    build = None
    if '--build' in argv:
        i = argv.index('--build')
        build = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    show_all = '--all' in argv
    argv = [a for a in argv if a != '--all']
    depth = 1
    if '-d' in argv:
        i = argv.index('-d')
        depth = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    cmd, args = argv[0], argv[1:]
    if cmd == 'find':
        cmd_find(args[0])
    elif cmd == 'info':
        cmd_info(args[0])
    elif cmd in ('callers', 'callees'):
        for n in resolve(args[0]):
            print(label(n['id']))
            walk([n['id']], 'up' if cmd == 'callers' else 'down', depth, build, show_all)
    elif cmd == 'uses':
        cmd_uses(args[0])
    elif cmd == 'usedby':
        cmd_usedby(args[0])
    elif cmd == 'nml':
        cmd_nml(args[0])
    elif cmd == 'diag':
        cmd_diag(args[0])
    elif cmd == 'build':
        cmd_build(args[0])
    elif cmd == 'path':
        cmd_path(args[0], args[1], build)
    else:
        print(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
