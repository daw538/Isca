#!/usr/bin/env python3
"""
Build a knowledge graph of the Isca Fortran source tree (src/).

Usage (from the repository root or anywhere):
    python3 docs/knowledge_graph/build_graph.py            # rebuild graph.json + generated/*.md
    python3 docs/knowledge_graph/build_graph.py --src PATH # use a different src directory

Outputs (written next to this script):
    graph.json              machine-readable nodes + edges (see SCHEMA.md)
    generated/modules/*.md  one reference page per Fortran module/program
    generated/*.md          module index, namelists, diagnostics, builds, tracers, input files

The extractor is a lightweight static parser, not a compiler. It:
  * reads free-form Fortran (.F90/.f90) and the Fortran include files they #include;
  * joins '&' continuation lines, strips comments, splits ';' statements;
  * applies object-like '#define' macros (needed for the templated mpp code);
  * does NOT evaluate #if/#ifdef: every statement is kept and labelled with the
    stack of preprocessor conditions it sits under (field "cpp");
  * resolves module names per build configuration (src/extra/model/*/path_names),
    because several module names are defined in more than one file;
  * resolves 'call X' and function references through host association,
    'use, only' lists (with renames), and re-exports of public use-associated names.
Only Python 3 standard library is needed.
"""

import argparse
import json
import os
import re
import sys
from collections import defaultdict, OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SRC = os.path.normpath(os.path.join(HERE, '..', '..', 'src'))

FORTRAN_EXT = ('.F90', '.f90')
# Files that are pure data tables / tests: parsed for structure but flagged.
DATA_TABLE_PAT = re.compile(r'(rrtmg_(lw|sw)_k_g\.f90|rr(lw|sw)_kg\d+\.f90)$')
TEST_PAT = re.compile(r'(^|/)test_[^/]*\.F90$')
# Include search path used by src/extra/python/isca/templates/compile.sh
INCLUDE_DIRS = ['shared/mpp/include', 'shared/include', 'shared/constants', 'include']

TYPE_KW = r'(?:real|integer|logical|complex|character|double\s*precision|type\s*\(|class\s*\()'
PREFIX_RE = (r'(?:(?:recursive|pure|elemental|impure|module)\s+|'
             r'(?:real|integer|logical|complex|character|double\s*precision)'
             r'(?:\s*\*\s*\d+|\s*\([^()]*(?:\([^()]*\)[^()]*)*\))?\s+|'
             r'(?:type|class)\s*\(\s*\w+\s*\)\s+)*')
PROC_RE = re.compile(r'^' + PREFIX_RE + r'(subroutine|function)\s+(\w+)\s*(?:\(([^)]*)\))?\s*(.*)$')
MODULE_RE = re.compile(r'^module\s+(\w+)\s*$')
PROGRAM_RE = re.compile(r'^program\s+(\w+)')
END_RE = re.compile(r'^end\s*(subroutine|function|module|program|interface|type|blockdata|block\s+data)?\b(?:\s+[\w()=+\-*/.<>]+)?\s*$')
INTERFACE_RE = re.compile(r'^(abstract\s+)?interface\b\s*(.*)$')
TYPE_DEF_RE = re.compile(r'^type\b(?!\s*\()(?:\s*,[^:]*)?\s*(?:::)?\s*(\w+)\s*$')
USE_RE = re.compile(r'^use\b\s*(?:,\s*(?:intrinsic|non_intrinsic)\s*)?(?:::)?\s*(\w+)\s*(?:,\s*(only)\s*:\s*(.*)|,\s*(.*))?$')
ACCESS_RE = re.compile(r'^(public|private)\b\s*(?:::)?\s*(.*)$')
NAMELIST_RE = re.compile(r'^namelist\b\s*(.*)$')
DECL_RE = re.compile(r'^(' + TYPE_KW + r'.*?)::(.*)$')
MODPROC_RE = re.compile(r'^(?:module\s+)?procedure\b\s*(?:::)?\s*(.*)$')
CALL_RE = re.compile(r'\bcall\s+([a-z_]\w*(?:\s*%\s*\w+)*)')
IDENT_PAREN_RE = re.compile(r'(?<![%\w])([a-z_]\w*)\s*\(')
STR_RE = re.compile(r"'(?:[^']|'')*'|\"(?:[^\"]|\"\")*\"")


# ----------------------------------------------------------------------------
# Low-level source handling
# ----------------------------------------------------------------------------

def strip_comment(line):
    """Return (code, comment) splitting at the first '!' outside quotes."""
    q = None
    for i, c in enumerate(line):
        if q:
            if c == q:
                q = None
        elif c in ('"', "'"):
            q = c
        elif c == '!':
            return line[:i], line[i + 1:]
    return line, ''


def split_top(s, sep=','):
    """Split on sep at paren depth 0, outside quotes."""
    out, depth, q, cur = [], 0, None, []
    for c in s:
        if q:
            cur.append(c)
            if c == q:
                q = None
            continue
        if c in ('"', "'"):
            q = c
        elif c in '([':
            depth += 1
        elif c in ')]':
            depth -= 1
        elif c == sep and depth == 0:
            out.append(''.join(cur))
            cur = []
            continue
        cur.append(c)
    out.append(''.join(cur))
    return [x.strip() for x in out]


def paren_body(s, start):
    """Given s[start] == '(', return content up to the matching ')'."""
    depth, q = 0, None
    for i in range(start, len(s)):
        c = s[i]
        if q:
            if c == q:
                q = None
            continue
        if c in ('"', "'"):
            q = c
        elif c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return s[start + 1:i]
    return s[start + 1:]


def unquote(s):
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "'\"":
        return s[1:-1]
    return None


class Stmt(object):
    __slots__ = ('code', 'low', 'file', 'line', 'cpp')

    def __init__(self, code, file, line, cpp):
        self.code = code.strip()
        self.low = mask_lower(self.code)
        self.file = file
        self.line = line
        self.cpp = cpp


def mask_lower(code):
    """Lower-case code outside string literals (literals kept verbatim)."""
    out, last = [], 0
    for m in STR_RE.finditer(code):
        out.append(code[last:m.start()].lower())
        out.append(m.group(0))
        last = m.end()
    out.append(code[last:].lower())
    return ''.join(out)


def no_strings(low):
    return STR_RE.sub("''", low)


class SourceReader(object):
    """Turns a Fortran file (with includes inlined) into a list of Stmt."""

    def __init__(self, src_root):
        self.src_root = src_root
        self.includes = defaultdict(set)   # file -> set(included files)
        self.unresolved_includes = defaultdict(set)
        self.cpp_flags = defaultdict(set)  # file -> flags tested
        self.comments = {}                 # file -> {line: comment text}

    def rel(self, path):
        return os.path.relpath(path, self.src_root)

    def find_include(self, name, from_file):
        cands = [os.path.join(os.path.dirname(from_file), name)]
        cands += [os.path.join(self.src_root, d, name) for d in INCLUDE_DIRS]
        for c in cands:
            if os.path.isfile(c):
                return c
        # last resort: unique basename anywhere in src
        hits = self._basename_index().get(os.path.basename(name), [])
        return hits[0] if len(hits) == 1 else None

    _bn = None

    def _basename_index(self):
        if self._bn is None:
            self._bn = defaultdict(list)
            for d, _, fs in os.walk(self.src_root):
                for f in fs:
                    self._bn[f].append(os.path.join(d, f))
        return self._bn

    def read(self, path):
        stmts = []
        defines = OrderedDict()
        self._read(path, path, stmts, [], defines, set())
        return stmts

    def _read(self, path, top, stmts, cpp_stack, defines, seen):
        if path in seen:
            return
        seen = seen | {path}
        rel = self.rel(path)
        with open(path, errors='replace') as fh:
            raw = fh.read().split('\n')
        com = self.comments.setdefault(rel, {})
        pending, pend_line = [], None
        for ln, text in enumerate(raw, 1):
            s = text.rstrip()
            st = s.lstrip()
            if st.startswith('#'):
                self._cpp(st, path, top, stmts, cpp_stack, defines, seen, rel)
                continue
            code, comment = strip_comment(s)
            if comment.strip() and not code.strip():
                com[ln] = comment.strip()
            if defines and code.strip():
                code = self._subst(code, defines)
            c = code.strip()
            if not c:
                continue
            if pending and c.startswith('&'):
                c = c[1:]
            cont = c.endswith('&')
            if cont:
                c = c[:-1]
            if not pending:
                pend_line = ln
            pending.append(c)
            if not cont:
                full = ' '.join(pending)
                pending = []
                cond = ' && '.join(cpp_stack)
                for part in split_top(full, ';'):
                    if part:
                        stmts.append(Stmt(part, rel, pend_line, cond))
        if pending:
            stmts.append(Stmt(' '.join(pending), rel, pend_line, ' && '.join(cpp_stack)))

    def _subst(self, code, defines):
        def rep(m):
            w = m.group(0)
            return defines.get(w, w)
        return re.sub(r'\b[A-Za-z_]\w*\b', rep, code)

    def _cpp(self, st, path, top, stmts, cpp_stack, defines, seen, rel):
        body = st[1:].strip()
        m = re.match(r'(\w+)\s*(.*)$', body)
        if not m:
            return
        d, arg = m.group(1), m.group(2).strip()
        toprel = self.rel(top)
        if d == 'ifdef':
            name = arg.split()[0] if arg else '?'
            cpp_stack.append(name)
            self.cpp_flags[toprel].add(name)
        elif d == 'ifndef':
            name = arg.split()[0] if arg else '?'
            cpp_stack.append('!' + name)
            self.cpp_flags[toprel].add(name)
        elif d == 'if':
            cpp_stack.append('(' + arg + ')')
            for f in re.findall(r'defined\s*\(?\s*(\w+)', arg):
                self.cpp_flags[toprel].add(f)
        elif d == 'elif':
            if cpp_stack:
                cpp_stack[-1] = 'else-if(' + arg + ')'
        elif d == 'else':
            if cpp_stack:
                t = cpp_stack[-1]
                cpp_stack[-1] = t[1:] if t.startswith('!') else '!' + t
        elif d == 'endif':
            if cpp_stack:
                cpp_stack.pop()
        elif d == 'define':
            mm = re.match(r'([A-Za-z_]\w*)(\s+(.*))?$', arg)
            if mm and '(' not in mm.group(1):
                defines[mm.group(1)] = (mm.group(3) or '').strip()
        elif d == 'undef':
            defines.pop(arg.split()[0] if arg else '', None)
        elif d == 'include':
            name = arg.strip().strip('"<>')
            inc = self.find_include(name, path)
            if inc is None:
                self.unresolved_includes[rel].add(name)
                return
            self.includes[rel].add(self.rel(inc))
            self._read(inc, top, stmts, cpp_stack, defines, seen)


# ----------------------------------------------------------------------------
# Structural parsing into scoping units
# ----------------------------------------------------------------------------

class Unit(object):
    """A module, program, or procedure."""

    def __init__(self, kind, name, file, line, parent=None):
        self.kind = kind            # module | program | subroutine | function
        self.name = name
        self.file = file
        self.line = line
        self.end_line = None
        self.parent = parent
        self.children = []          # contained procedures
        self.uses = []              # dicts {module, only, renames, line, cpp}
        self.calls = []             # dicts {name, line, cpp, kind}
        self.funcrefs = []          # candidate identifiers followed by '('
        self.decls = {}             # var -> {type, attrs, init}
        self.args = []
        self.result = None
        self.public = set()
        self.private = set()
        self.default_private = False
        self.generics = {}          # generic name -> [specific names]
        self.generic_lines = {}
        self.namelists = OrderedDict()  # group -> [vars] (+line)
        self.nml_lines = {}
        self.diag = []              # registered diag fields
        self.send_data = []         # send_data calls
        self.tracers = []
        self.input_files = []
        self.strings_first_comment = None
        self.contains_seen = False
        self.cpp_header = ''

    @property
    def module(self):
        u = self
        while u.parent is not None:
            u = u.parent
        return u

    def qual(self):
        parts, u = [], self
        while u is not None:
            parts.append(u.name)
            u = u.parent
        return '::'.join(reversed(parts))


def parse_decl(stmt_low, stmt_code):
    m = DECL_RE.match(stmt_low)
    if not m:
        return None
    spec, ents = m.group(1), m.group(2)
    # recover original-case remainder for init values
    idx = stmt_code.find('::')
    ents_code = stmt_code[idx + 2:] if idx >= 0 else ents
    parts = split_top(spec)
    typ = parts[0].strip()
    attrs = [p.strip() for p in parts[1:]]
    out = []
    for e_low, e_code in zip(split_top(ents), split_top(ents_code)):
        mm = re.match(r'([a-z_]\w*)\s*(\([^=]*?\))?\s*(\*\s*\S+)?\s*(=>?\s*(.*))?$', e_low, re.S)
        if not mm:
            continue
        init = None
        if mm.group(4):
            k = e_code.find('=')
            init = e_code[k + 1:].lstrip('>').strip() if k >= 0 else mm.group(5)
        out.append((mm.group(1), typ, attrs + ([('dimension' + mm.group(2))] if mm.group(2) else []), init))
    return out


def parse_file(stmts, path_rel):
    units_top = []
    stack = []        # entries: Unit or ('interface', name, Unit) or ('type',)
    in_interface = None

    def cur_unit():
        for s in reversed(stack):
            if isinstance(s, Unit):
                return s
        return None

    for st in stmts:
        low = st.low
        nl = no_strings(low)

        # ---- END statements
        m = END_RE.match(nl)
        if m and not m.group(1) and nl.strip() != 'end':
            m = None  # 'end if', 'end do', 'end select', ... are not scope ends
        if m:
            what = (m.group(1) or '').replace(' ', '')
            if what == 'interface':
                while stack and not (isinstance(stack[-1], tuple) and stack[-1][0] == 'interface'):
                    stack.pop()
                if stack:
                    stack.pop()
                in_interface = None
                continue
            if what == 'type':
                if stack and isinstance(stack[-1], tuple) and stack[-1][0] == 'type':
                    stack.pop()
                continue
            # pop to innermost unit (or interface body)
            if stack and isinstance(stack[-1], tuple) and stack[-1][0] == 'ifacebody':
                stack.pop()
                continue
            if stack and isinstance(stack[-1], tuple) and stack[-1][0] == 'type' and not what:
                stack.pop()
                continue
            while stack and not isinstance(stack[-1], Unit):
                stack.pop()
            if stack:
                u = stack.pop()
                u.end_line = st.line
            continue

        # ---- inside interface block
        if stack and isinstance(stack[-1], tuple) and stack[-1][0] == 'ifacebody':
            continue  # skip spec of explicit interface bodies
        if stack and isinstance(stack[-1], tuple) and stack[-1][0] == 'interface':
            gname = stack[-1][1]
            host = stack[-1][2]
            mp = MODPROC_RE.match(nl)
            if mp:
                names = [x.strip() for x in mp.group(1).split(',') if x.strip()]
                if gname:
                    host.generics.setdefault(gname, []).extend(names)
                continue
            pm = PROC_RE.match(nl)
            if pm:
                # explicit interface body: record specific name under generic
                if gname and host is not None:
                    host.generics.setdefault(gname, []).append(pm.group(2))
                elif host is not None:
                    host.generics.setdefault('__explicit_interfaces__', []).append(pm.group(2))
                stack.append(('ifacebody',))
            continue

        # ---- MODULE / PROGRAM
        m = MODULE_RE.match(nl)
        if m and not nl.startswith('module procedure'):
            u = Unit('module', m.group(1), st.file, st.line)
            u.cpp_header = st.cpp
            units_top.append(u)
            stack.append(u)
            continue
        m = PROGRAM_RE.match(nl)
        if m:
            u = Unit('program', m.group(1), st.file, st.line)
            u.cpp_header = st.cpp
            units_top.append(u)
            stack.append(u)
            continue

        # ---- procedure start
        m = PROC_RE.match(nl)
        if m and not nl.startswith('module procedure'):
            parent = cur_unit()
            u = Unit(m.group(1), m.group(2), st.file, st.line, parent)
            u.cpp_header = st.cpp
            if m.group(3):
                u.args = [a.strip() for a in m.group(3).split(',') if a.strip()]
            rm = re.search(r'result\s*\(\s*(\w+)\s*\)', m.group(4) or '')
            u.result = rm.group(1) if rm else (u.name if u.kind == 'function' else None)
            pref = nl[:m.start(1)].strip()
            if u.kind == 'function' and pref:
                u.decls.setdefault(u.result, {'type': re.sub(r'\b(recursive|pure|elemental|impure)\b', '', pref).strip(), 'attrs': [], 'init': None})
            if parent is None:
                units_top.append(u)  # external procedure
            else:
                parent.children.append(u)
            stack.append(u)
            continue

        # ---- interface / derived type
        m = INTERFACE_RE.match(nl)
        if m:
            gname = m.group(2).strip() or None
            if gname:
                gname = re.sub(r'\s+', '', gname)
            stack.append(('interface', gname, cur_unit()))
            if gname and cur_unit() is not None:
                cur_unit().generic_lines.setdefault(gname, st.line)
            continue
        m = TYPE_DEF_RE.match(nl)
        if m and not nl.startswith('type is'):
            stack.append(('type', m.group(1)))
            continue
        if stack and isinstance(stack[-1], tuple) and stack[-1][0] == 'type':
            continue  # skip derived-type components

        u = cur_unit()
        if u is None:
            continue

        if nl == 'contains':
            u.contains_seen = True
            continue

        # ---- USE
        m = USE_RE.match(nl)
        if m:
            entry = {'module': m.group(1), 'only': None, 'renames': {}, 'line': st.line,
                     'file': st.file, 'cpp': st.cpp}
            lst = m.group(3) if m.group(2) else m.group(4)
            if m.group(2):
                entry['only'] = []
            if lst:
                for item in split_top(lst):
                    if not item:
                        continue
                    if '=>' in item:
                        loc, rem = [x.strip() for x in item.split('=>', 1)]
                        entry['renames'][loc] = rem
                        if entry['only'] is not None:
                            entry['only'].append(loc)
                    elif entry['only'] is not None:
                        entry['only'].append(re.sub(r'\s+', '', item))
            u.uses.append(entry)
            continue

        # ---- PUBLIC / PRIVATE
        m = ACCESS_RE.match(nl)
        if m and u.kind == 'module':
            names = [re.sub(r'\s+', '', x) for x in split_top(m.group(2))] if m.group(2).strip() else []
            if not names:
                u.default_private = (m.group(1) == 'private')
            else:
                (u.public if m.group(1) == 'public' else u.private).update(n for n in names if n)
            continue

        # ---- NAMELIST
        m = NAMELIST_RE.match(nl)
        if m:
            rest = m.group(1)
            for gm in re.finditer(r'/\s*(\w+)\s*/([^/]*)', rest):
                g = gm.group(1)
                vs = [v.strip() for v in gm.group(2).split(',') if v.strip()]
                u.namelists.setdefault(g, []).extend(vs)
                u.nml_lines.setdefault(g, (st.file, st.line))
            continue

        # ---- declarations
        if re.match(TYPE_KW, nl) and '::' in nl:
            ds = parse_decl(low, st.code)
            if ds:
                for name, typ, attrs, init in ds:
                    u.decls[name] = {'type': typ, 'attrs': attrs, 'init': init, 'line': st.line}
                    if u.kind == 'module':
                        if 'public' in attrs:
                            u.public.add(name)
                        if 'private' in attrs:
                            u.private.add(name)
                continue

        # ---- executable content of interest
        for cm in CALL_RE.finditer(nl):
            name = re.sub(r'\s+', '', cm.group(1))
            u.calls.append({'name': name, 'line': st.line, 'file': st.file, 'cpp': st.cpp})
        if u.kind in ('subroutine', 'function', 'program'):
            for fm in IDENT_PAREN_RE.finditer(nl):
                w = fm.group(1)
                if w in ('call', 'if', 'while', 'case', 'select', 'where', 'forall', 'allocate',
                         'deallocate', 'write', 'read', 'print', 'open', 'close', 'inquire',
                         'format', 'return', 'stop', 'elseif', 'then', 'go', 'goto'):
                    continue
                u.funcrefs.append((w, st.line, st.file, st.cpp))

        # diag registration
        for rm in re.finditer(r'(?:(\w+(?:\s*\([^)]*\))?)\s*=\s*)?\b(register_diag_field|register_static_field)\s*\(', low):
            body = paren_body(low, rm.end() - 1)
            body_code = paren_body(st.code, rm.end() - 1) if len(st.code) == len(low) else body
            args = split_top(body_code)
            kw = {}
            pos = []
            for a in args:
                km = re.match(r'([A-Za-z_]\w*)\s*=(?!=)\s*(.*)$', a, re.S)
                if km and not a.strip().startswith(("'", '"')):
                    kw[km.group(1).lower()] = km.group(2).strip()
                else:
                    pos.append(a)
            static = rm.group(2) == 'register_static_field'
            def P(i):
                return pos[i] if len(pos) > i else None
            rec = {
                'id_var': re.sub(r'\s+', '', rm.group(1)) if rm.group(1) else None,
                'module_arg': P(0), 'field_expr': P(1),
                'field': unquote(P(1) or '') if P(1) else None,
                'long_name': kw.get('long_name') or (P(3) if static else P(4)),
                'units': kw.get('units') or (P(4) if static else P(5)),
                'static': static, 'line': st.line, 'file': st.file, 'cpp': st.cpp,
            }
            for k in ('long_name', 'units'):
                if rec[k] is not None:
                    q = unquote(rec[k])
                    rec[k] = q if q is not None else rec[k]
            u.diag.append(rec)
        for sm in re.finditer(r'\bsend_data\s*\(', low):
            args = split_top(paren_body(st.code, sm.end() - 1))
            if args:
                u.send_data.append({'id_var': re.sub(r'\s+', '', args[0]).lower(),
                                    'data': args[1] if len(args) > 1 else None,
                                    'line': st.line, 'file': st.file})
        for tm in re.finditer(r'\bget_tracer_index\s*\(', low):
            args = split_top(paren_body(st.code, tm.end() - 1))
            if len(args) > 1 and unquote(args[1]) is not None:
                u.tracers.append({'tracer': unquote(args[1]), 'line': st.line, 'file': st.file})
        for lit in STR_RE.findall(st.code):
            v = lit[1:-1]
            if v.startswith('INPUT/') or re.search(r'\.(nc|res|txt|dat)$', v):
                u.input_files.append({'path': v, 'line': st.line, 'file': st.file})
    return units_top


def first_comment_block(comments, start_line, end_line, maxlines=12):
    """Descriptive comment text inside [start_line, end_line), skipping licence banners."""
    lines = []
    if not comments:
        return ''
    skip = re.compile(r'(GNU|General Public License|Free Software|WITHOUT ANY WARRANTY|'
                      r'MERCHANTABILITY|FITNESS FOR A|copy of the GNU|Flexible Modeling System|'
                      r'^[-=!*#~ ]*$|\$Id|\$Name|cvs|version\s*=|tagname|^<CONTACT|^</|^<REVIEWER|'
                      r'^<HISTORY|^<LICENSE|FMS is free|you can redistribute|along with FMS|'
                      r'Boston, MA|59 Temple|for more details)', re.I)
    for ln in range(start_line, end_line):
        c = comments.get(ln)
        if c is None:
            if lines and ln - 1 in comments:
                # stop at the first gap after collecting something substantial
                if len(lines) >= 3:
                    break
            continue
        t = c.strip().strip('!').strip()
        t = re.sub(r'</?(OVERVIEW|DESCRIPTION|TT|B|I|LINK[^>]*|PRE)>', '', t, flags=re.I).strip()
        if not t or skip.search(t):
            continue
        lines.append(t)
        if len(lines) >= maxlines:
            break
    return ' '.join(lines)


# Macros always defined by src/extra/python/isca/templates/compile.sh
BUILD_CPP = {'COLUMN_MODEL', 'RRTM_NO_COMPILE', 'SOC_NO_COMPILE'}
DEFAULT_CPP = {'use_libMPI', 'use_netCDF', 'use_LARGEFILE', 'INTERNAL_FILE_NML', 'OVERLOAD_C8'}


def cpp_consistent(cond):
    """False if a simple '#ifdef X' / '#ifndef X' term contradicts the default Isca flags.
    Only used to choose between duplicate definitions of the same procedure (e.g. mpp's MPI vs
    SHMEM vs no-comm variants); a term that cannot be evaluated counts as consistent."""
    for t in (cond or '').split(' && '):
        t = t.strip()
        if t.lstrip('!') in BUILD_CPP:
            continue  # build-selected flags are resolved per build (query.py --build), never here
        if not t or t.startswith('(') or t.startswith('else-if'):
            if 'defined' in t:
                # evaluate '(defined(a) || defined(b))' style when it only mentions macros
                expr = re.sub(r'!\s*defined\s*\(?\s*(\w+)\s*\)?', lambda m: str(m.group(1) not in DEFAULT_CPP), t)
                expr = re.sub(r'defined\s*\(?\s*(\w+)\s*\)?', lambda m: str(m.group(1) in DEFAULT_CPP), expr)
                expr = expr.replace('else-if', '').replace('||', ' or ').replace('&&', ' and ').replace('!', ' not ')
                if re.fullmatch(r'[\s()]*((True|False|and|or|not)[\s()]*)+', expr):
                    try:
                        if not eval(expr):
                            return False
                    except Exception:
                        pass
            continue
        if t.startswith('!'):
            if t[1:] in DEFAULT_CPP:
                return False
        elif re.fullmatch(r'\w+', t) and t not in DEFAULT_CPP:
            return False
    return True


# ----------------------------------------------------------------------------
# Graph assembly
# ----------------------------------------------------------------------------

def load_builds(src):
    builds = OrderedDict()
    base = os.path.join(src, 'extra', 'model')
    for b in sorted(os.listdir(base)):
        pn = os.path.join(base, b, 'path_names')
        if os.path.isfile(pn):
            with open(pn) as fh:
                files = [l.strip() for l in fh if l.strip() and not l.strip().startswith('#')]
            ft = os.path.join(base, b, 'field_table')
            tracers = []
            if os.path.isfile(ft):
                with open(ft) as fh:
                    tracers = re.findall(r'"tracer"\s*,\s*"atmos_mod"\s*,\s*"(\w+)"', fh.read(), re.I)
            builds[b] = {'files': files, 'field_table_tracers': tracers}
    return builds


def load_codebase_flags(src):
    """Map build name -> CPP flags added by src/extra/python/isca/codebase.py."""
    p = os.path.join(src, 'extra', 'python', 'isca', 'codebase.py')
    res = {}
    if not os.path.isfile(p):
        return res
    text = open(p).read()
    classes = re.split(r'\nclass\s+', text)
    info = {}
    for c in classes[1:]:
        hdr = re.match(r'(\w+)\s*\(([^)]*)\)', c)
        if not hdr:
            continue
        name_m = re.search(r"^\s+name\s*=\s*'(\w+)'", c, re.M)
        exe_m = re.search(r"executable_name\s*=\s*'([\w.]+)'", c)
        flags = re.findall(r"compile_flags\.append\('(-D\w+)'\)", c)
        info[hdr.group(1)] = {'base': hdr.group(2).strip(), 'name': name_m.group(1) if name_m else None,
                              'exe': exe_m.group(1) if exe_m else None, 'flags': flags}
    # inherit (DryCodeBase(GreyCodeBase) etc.)
    def resolve(cls, seen=()):
        d = info.get(cls)
        if d is None or cls in seen:
            return [], None, None
        f, n, e = resolve(d['base'], seen + (cls,))
        return sorted(set(f + d['flags'])), d['name'] or n, d['exe'] or e
    for cls in info:
        f, n, e = resolve(cls)
        if n:
            res[n] = {'class': cls, 'flags': f, 'executable': e}
    return res


def build(src):
    reader = SourceReader(src)
    builds = load_builds(src)
    cb_flags = load_codebase_flags(src)
    file_builds = defaultdict(list)
    for b, d in builds.items():
        for f in d['files']:
            file_builds[os.path.normpath(f)].append(b)

    files = []
    for d, _, fs in os.walk(src):
        for f in sorted(fs):
            if f.endswith(FORTRAN_EXT):
                files.append(os.path.join(d, f))
    files.sort()

    all_units = []
    file_info = OrderedDict()
    for path in files:
        rel = reader.rel(path)
        stmts = reader.read(path)
        units = parse_file(stmts, rel)
        nlines = sum(1 for _ in open(path, errors='replace'))
        file_info[rel] = {'units': units, 'lines': nlines}
        all_units.extend(units)

    def walk_units(u):
        yield u
        for c in u.children:
            for x in walk_units(c):
                yield x

    for u0 in all_units:
        for u in walk_units(u0):
            names = defaultdict(list)
            for c in u.children:
                names[c.name].append(c)
            drop = set()
            for nm, cs in names.items():
                if len(cs) > 1:
                    ok = [c for c in cs if cpp_consistent(c.cpp_header)]
                    if ok:
                        drop.update(id(c) for c in cs if c is not ok[0])
            if drop:
                u.children = [c for c in u.children if id(c) not in drop]

    # included-only files are not compiled as their own translation units
    included_files = set()
    for s in reader.includes.values():
        included_files |= s

    # ---- module tables
    mods_by_name = defaultdict(list)   # name -> [Unit]
    for u in all_units:
        if u.kind == 'module':
            mods_by_name[u.name].append(u)

    def builds_of(rel):
        return file_builds.get(rel, [])

    def pick_module(name, from_rel):
        cands = mods_by_name.get(name, [])
        if len(cands) <= 1:
            return cands
        fb = set(builds_of(from_rel))
        if fb:
            same = [c for c in cands if fb & set(builds_of(c.file))]
            if same:
                # prefer same directory tree when several
                if len(same) > 1:
                    d = os.path.dirname(from_rel)
                    best = sorted(same, key=lambda c: -len(os.path.commonprefix([d, os.path.dirname(c.file)])))
                    return best
                return same
        d = os.path.dirname(from_rel)
        return sorted(cands, key=lambda c: -len(os.path.commonprefix([d, os.path.dirname(c.file)])))

    prog_count = defaultdict(int)
    for u in all_units:
        if u.kind == 'program':
            prog_count[u.name] += 1

    ext_procs = defaultdict(list)       # top-level subroutines/functions outside modules
    for u in all_units:
        if u.kind in ('subroutine', 'function'):
            ext_procs[u.name].append(u)

    # ---- export tables
    def local_names(mod):
        names = {}
        for c in mod.children:
            names[c.name] = ('proc', c)
        for g, sp in mod.generics.items():
            if g != '__explicit_interfaces__':
                names[g] = ('generic', (mod, g))
        return names

    export_cache = {}

    def exports(mod, depth=0):
        """name -> ('proc', Unit) | ('generic', (mod, gname)) for public names, incl. re-exports."""
        key = id(mod)
        if key in export_cache:
            return export_cache[key]
        export_cache[key] = {}
        res = {}
        if depth < 8:
            for use in mod.uses:
                tgt = pick_module(use['module'], mod.file)
                if not tgt:
                    continue
                ex = exports(tgt[0], depth + 1)
                if use['only'] is not None:
                    for loc in use['only']:
                        rem = use['renames'].get(loc, loc)
                        if rem in ex:
                            res[loc] = ex[rem]
                else:
                    for n, v in ex.items():
                        res[n] = v
                    for loc, rem in use['renames'].items():
                        if rem in ex:
                            res[loc] = ex[rem]
        res.update(local_names(mod))
        out = {}
        for n, v in res.items():
            if n in mod.public or (not mod.default_private and n not in mod.private):
                out[n] = v
        export_cache[key] = out
        return out

    def alt_modules(tgt):
        """Candidates for a module name: the preferred one plus same-named modules that are
        compiled in builds disjoint from it (e.g. atmosphere_mod for solo/barotropic/shallow)."""
        if not tgt:
            return []
        res = [tgt[0]]
        used = set(builds_of(tgt[0].file))
        for c in tgt[1:]:
            cb = set(builds_of(c.file))
            if cb and not (cb & used):
                res.append(c)
                used |= cb
        return res

    def resolve_all(unit, name):
        """All plausible resolutions of an identifier visible in `unit`.
        Returns [(target, how, cpp_of_use)]. Several entries arise when the name is imported by
        alternative #ifdef'd use statements, or from same-named modules in different builds."""
        u = unit
        while u is not None:
            for c in u.children:
                if c.name == name:
                    return [(('proc', c), 'host', None)]
            if name in u.generics and name != '__explicit_interfaces__':
                return [(('generic', (u, name)), 'host', None)]
            found = []
            for use in u.uses:
                tgt = pick_module(use['module'], u.file)
                if not tgt:
                    continue
                if use['only'] is not None:
                    if name not in use['only']:
                        continue
                    rem = use['renames'].get(name, name)
                else:
                    rem = use['renames'].get(name, name)
                    if name not in use['renames'] and name in use['renames'].values():
                        continue
                for m in alt_modules(tgt):
                    ex = exports(m)
                    if rem in ex:
                        found.append((ex[rem], 'use:' + use['module'], use['cpp'] or None))
                if found and not use['cpp'] and use['only'] is not None:
                    break  # unconditional explicit import: authoritative
            if found:
                # de-duplicate on target
                order, merged = [], {}
                for r, how, cpp in found:
                    k = id(r[1]) if r[0] == 'proc' else (id(r[1][0]), r[1][1])
                    if k not in merged:
                        order.append(k)
                        merged[k] = [r, how, cpp]
                    elif merged[k][2] != cpp:
                        merged[k][2] = None  # imported under several conditions: treat as unconditional
                return [tuple(merged[k]) for k in order]
            u = u.parent
        # external (non-module) procedure defined somewhere in src/
        cands = ext_procs.get(name, [])
        if cands:
            fb = set(builds_of(unit.file))
            pref = [c for c in cands if fb & set(builds_of(c.file))] or cands
            return [(('proc', pref[0]), 'external_procedure', None)]
        return []

    def join_cpp(*conds):
        terms = []
        for c in conds:
            for t in (c or '').split(' && '):
                if t and t not in terms:
                    terms.append(t)
        return ' && '.join(terms) or None

    def resolve_name(unit, name):
        r = resolve_all(unit, name)
        return (r[0][0], r[0][1]) if r else (None, None)

    def lookup_string_const(unit, var, depth=0):
        """Value of a character constant visible in unit (host or use association)."""
        x = unit
        while x is not None:
            dd = x.decls.get(var)
            if dd and dd.get('init') and unquote(dd['init']) is not None:
                return unquote(dd['init'])
            x = x.parent
        if depth > 3:
            return None
        x = unit
        while x is not None:
            for use in x.uses:
                if use['only'] is not None and var not in use['only']:
                    continue
                for m in pick_module(use['module'], x.file)[:1]:
                    v = lookup_string_const(m, use['renames'].get(var, var), depth + 1)
                    if v is not None:
                        return v
            x = x.parent
        return None

    # ---- nodes / edges
    nodes = OrderedDict()
    edges = []

    def add_node(nid, **attrs):
        if nid not in nodes:
            nodes[nid] = dict(id=nid, **attrs)
        return nodes[nid]

    def uid(u):
        if u.kind in ('module', 'program'):
            dup = (len(mods_by_name.get(u.name, [])) > 1 if u.kind == 'module'
                   else prog_count.get(u.name, 0) > 1)
            return '%s:%s' % (u.kind, u.name) + ('@' + u.file if dup else '')
        mod = u.module
        base = uid(mod) if mod.kind in ('module', 'program') else 'file:' + u.file
        chain = []
        x = u
        while x.parent is not None:
            chain.append(x.name)
            x = x.parent
        if u.parent is None:
            return 'proc:%s@%s' % (u.name, u.file)
        return 'proc:' + base.split(':', 1)[1] + '::' + '::'.join(reversed(chain))

    def gid(mod, g):
        return 'generic:' + uid(mod).split(':', 1)[1] + '::' + g

    def sig(u):
        parts = []
        for a in u.args:
            d = u.decls.get(a.lower())
            if d:
                intent = [x for x in d['attrs'] if x.startswith('intent')]
                opt = 'optional' if 'optional' in d['attrs'] else ''
                dims = [x[9:] for x in d['attrs'] if x.startswith('dimension')]
                t = d['type'] + (dims[0] if dims else '')
                parts.append({'name': a, 'type': t, 'intent': intent[0].replace('intent', '').strip('() ') if intent else '',
                              'optional': bool(opt)})
            else:
                parts.append({'name': a, 'type': '?', 'intent': '', 'optional': False})
        return parts

    for rel, info in file_info.items():
        add_node('file:' + rel, kind='file', name=os.path.basename(rel), file=rel, lines=info['lines'],
                 builds=builds_of(rel), cpp_flags=sorted(reader.cpp_flags.get(rel, [])),
                 data_table=bool(DATA_TABLE_PAT.search(rel)), test=bool(TEST_PAT.search(rel)),
                 include_only=rel in included_files)
        for inc in sorted(reader.includes.get(rel, [])):
            edges.append({'src': 'file:' + rel, 'dst': 'file:' + inc, 'type': 'includes'})
            add_node('file:' + inc, kind='file', name=os.path.basename(inc), file=inc, builds=[], include_only=True)

    def walk(u):
        yield u
        for c in u.children:
            for x in walk(c):
                yield x

    nml_index = []
    diag_index = []
    tracer_index = []
    input_index = []
    for u0 in all_units:
        for u in walk(u0):
            nid = uid(u)
            com = reader.comments.get(u.file, {})
            if u.kind in ('module', 'program'):
                desc = first_comment_block(com, max(1, u.line - 40), u.line, 6) if u.line > 1 else ''
                desc2 = first_comment_block(com, u.line, (u.end_line or u.line + 200), 12)
                public = sorted(u.public) if u.default_private else sorted(
                    [c.name for c in u.children if c.name not in u.private] +
                    [g for g in u.generics if g != '__explicit_interfaces__' and g not in u.private] +
                    [n for n in u.public])
                add_node(nid, kind=u.kind, name=u.name, file=u.file, line=u.line, end_line=u.end_line,
                         description=(desc2 or desc)[:1200], builds=builds_of(u.file),
                         default_private=u.default_private, public=sorted(set(public)),
                         cpp=u.cpp_header)
                edges.append({'src': 'file:' + u.file, 'dst': nid, 'type': 'defines'})
                # module variables (public ones and namelist ones are most useful)
                for g, vs in u.namelists.items():
                    gnode = 'namelist:' + g + ('@' + u.name if g in [n['group'] for n in nml_index] else '')
                    vars_ = []
                    for v in vs:
                        d = u.decls.get(v.lower(), {})
                        init = d.get('init')
                        if init and re.match(r'^[A-Za-z_]\w*$', init.strip()):
                            pd = u.decls.get(init.strip().lower())
                            if pd and 'parameter' in pd.get('attrs', []) and pd.get('init'):
                                init = '%s (= %s)' % (init.strip(), pd['init'])
                        vars_.append({'name': v, 'type': d.get('type', '?'),
                                      'dims': [a[9:] for a in d.get('attrs', []) if a.startswith('dimension')],
                                      'default': init})
                    f, ln = u.nml_lines[g]
                    add_node(gnode, kind='namelist', name=g, module=u.name, file=f, line=ln, variables=vars_)
                    edges.append({'src': nid, 'dst': gnode, 'type': 'reads_namelist'})
                    nml_index.append({'group': g, 'module': u.name, 'file': f, 'line': ln, 'variables': vars_})
                pub_vars = []
                for vn, d in u.decls.items():
                    if (vn in u.public) or (not u.default_private and vn not in u.private):
                        pub_vars.append({'name': vn, 'type': d['type'], 'attrs': d['attrs'], 'init': d['init']})
                nodes[nid]['public_variables'] = pub_vars if len(pub_vars) < 400 else pub_vars[:400]
                for g, sp in u.generics.items():
                    if g == '__explicit_interfaces__':
                        nodes[nid]['explicit_interfaces'] = sp
                        continue
                    gn = gid(u, g)
                    add_node(gn, kind='generic', name=g, module=u.name, file=u.file,
                             line=u.generic_lines.get(g), specifics=sp)
                    edges.append({'src': nid, 'dst': gn, 'type': 'contains'})
                    for s in sp:
                        tgt = [c for c in u.children if c.name == s]
                        if tgt:
                            edges.append({'src': gn, 'dst': uid(tgt[0]), 'type': 'specific'})
                        else:
                            r, _ = resolve_name(u, s)
                            if r and r[0] == 'proc':
                                edges.append({'src': gn, 'dst': uid(r[1]), 'type': 'specific'})
            else:
                desc = first_comment_block(com, u.line + 1, min(u.line + 30, u.end_line or u.line + 30), 4)
                if not desc:
                    desc = first_comment_block(com, max(1, u.line - 8), u.line, 4)
                add_node(nid, kind=u.kind, name=u.name, file=u.file, line=u.line, end_line=u.end_line,
                         module=(u.module.name if u.parent is not None else None), args=sig(u), result=u.result, description=desc[:600],
                         cpp=u.cpp_header,
                         public=(u.parent is not None and u.parent.kind == 'module' and
                                 (u.name in u.parent.public or (not u.parent.default_private and u.name not in u.parent.private))))
                edges.append({'src': uid(u.parent) if u.parent else 'file:' + u.file, 'dst': nid, 'type': 'contains'})

            # uses
            for use in u.uses:
                tgt = pick_module(use['module'], u.file)
                dst = uid(tgt[0]) if tgt else 'external_module:' + use['module']
                if not tgt:
                    add_node(dst, kind='external_module', name=use['module'])
                edges.append({'src': nid, 'dst': dst, 'type': 'uses', 'only': use['only'],
                              'renames': use['renames'] or None, 'line': use['line'], 'file': use['file'],
                              'cpp': use['cpp'] or None,
                              'ambiguous': [uid(t) for t in tgt[1:]] or None})
            # calls
            seen_calls = set()
            for c in u.calls:
                name = c['name']
                if '%' in name:
                    dst = 'typebound:' + name.split('%')[-1]
                    add_node(dst, kind='typebound', name=name.split('%')[-1])
                    edges.append({'src': nid, 'dst': dst, 'type': 'calls', 'line': c['line'], 'file': c['file'],
                                  'cpp': c['cpp'] or None, 'via': 'typebound'})
                    continue
                res = resolve_all(u, name)
                if not res:
                    dst = 'external:' + name
                    add_node(dst, kind='external', name=name)
                    edges.append({'src': nid, 'dst': dst, 'type': 'calls', 'line': c['line'], 'file': c['file'],
                                  'cpp': c['cpp'] or None, 'via': 'unresolved'})
                    continue
                for r, how, ucpp in res:
                    dst = uid(r[1]) if r[0] == 'proc' else gid(*r[1])
                    cpp = join_cpp(c['cpp'], ucpp)
                    e = {'src': nid, 'dst': dst, 'type': 'calls', 'line': c['line'], 'file': c['file'],
                         'cpp': cpp, 'via': how}
                    if len(res) > 1:
                        e['alternative'] = True
                    edges.append(e)
            for (w, line, f, cpp) in u.funcrefs:
                if w in u.decls and w != u.result:
                    continue
                for r, how, ucpp in resolve_all(u, w):
                    if r[0] == 'proc':
                        if r[1].kind != 'function':
                            continue
                        dst = uid(r[1])
                    else:
                        gm, gname = r[1]
                        specs = gm.generics.get(gname, [])
                        if not any(c.kind == 'function' and c.name in specs for c in gm.children):
                            continue
                        dst = gid(gm, gname)
                    key = (dst, line)
                    if key in seen_calls:
                        continue
                    seen_calls.add(key)
                    edges.append({'src': nid, 'dst': dst, 'type': 'calls', 'line': line, 'file': f,
                                  'cpp': join_cpp(cpp, ucpp), 'via': how,
                                  'function_ref': True})
            # diagnostics
            for d in u.diag:
                fname = d['field'] or d['field_expr']
                # resolve the module-name argument (usually a character parameter) to its string
                diag_module = None
                ma = (d['module_arg'] or '').strip()
                if unquote(ma) is not None:
                    diag_module = unquote(ma)
                elif re.match(r'^[A-Za-z_]\w*$', ma):
                    diag_module = lookup_string_const(u, ma.lower())
                d['diag_module'] = diag_module
                dn = 'diag:%s/%s' % (u.module.name, fname)
                n = add_node(dn, kind='diag_field', name=fname, module_arg=d['module_arg'],
                             diag_module=diag_module,
                             module=u.module.name, file=d['file'], line=d['line'],
                             long_name=d['long_name'], units=d['units'], static=d['static'],
                             id_var=d['id_var'], cpp=d['cpp'] or None, sent_data=[])
                edges.append({'src': nid, 'dst': dn, 'type': 'registers_diag', 'line': d['line']})
                diag_index.append(dict(d, module=u.module.name, procedure=u.name))
            for t in u.tracers:
                tn = 'tracer:' + t['tracer']
                add_node(tn, kind='tracer', name=t['tracer'])
                edges.append({'src': nid, 'dst': tn, 'type': 'queries_tracer', 'line': t['line'], 'file': t['file']})
                tracer_index.append(dict(t, module=u.module.name, procedure=u.name))
            for fi in u.input_files:
                input_index.append(dict(fi, module=u.module.name, procedure=u.name))

    # link send_data(id_x, data) to registered fields in the same module
    diag_by_mod_id = defaultdict(list)
    for nid, n in nodes.items():
        if n['kind'] == 'diag_field' and n.get('id_var'):
            diag_by_mod_id[(n['module'], n['id_var'].lower())].append(n)
    for u0 in all_units:
        for u in walk(u0):
            for s in u.send_data:
                for n in diag_by_mod_id.get((u.module.name, s['id_var']), []):
                    n['sent_data'].append({'data': s['data'], 'procedure': u.name, 'line': s['line'], 'file': s['file']})

    # reverse 'used_by' counts and module dependency summary
    meta = {
        'generator': 'docs/knowledge_graph/build_graph.py',
        'src_root': 'src',
        'n_files': len(file_info),
        'builds': {b: {'n_files': len(d['files']), 'field_table_tracers': d['field_table_tracers'],
                       'python_codebase': cb_flags.get(b)} for b, d in builds.items()},
        'unresolved_includes': {k: sorted(v) for k, v in reader.unresolved_includes.items()},
        'missing_from_tree': sorted(set(f for b in builds.values() for f in b['files']
                                        if not os.path.exists(os.path.join(src, f)))),
        'duplicate_modules': {k: [u.file for u in v] for k, v in mods_by_name.items() if len(v) > 1},
    }
    return {'meta': meta, 'nodes': list(nodes.values()), 'edges': edges,
            'indexes': {'namelists': nml_index, 'diagnostics': diag_index,
                        'tracers': tracer_index, 'input_files': input_index}}


# ----------------------------------------------------------------------------
# Markdown generation
# ----------------------------------------------------------------------------

def md_escape(s):
    return (s or '').replace('|', '\\|').replace('\n', ' ')


def write_markdown(g, outdir):
    gen = os.path.join(outdir, 'generated')
    mdir = os.path.join(gen, 'modules')
    os.makedirs(mdir, exist_ok=True)
    for f in os.listdir(mdir):
        if f.endswith('.md'):
            os.remove(os.path.join(mdir, f))
    nodes = {n['id']: n for n in g['nodes']}
    out_e = defaultdict(list)
    in_e = defaultdict(list)
    for e in g['edges']:
        out_e[e['src']].append(e)
        in_e[e['dst']].append(e)

    def owner_module(nid):
        n = nodes.get(nid, {})
        if n.get('kind') in ('module', 'program'):
            return nid
        if n.get('kind') in ('subroutine', 'function', 'generic', 'diag_field', 'namelist'):
            # walk contains edges upward
            for e in in_e[nid]:
                if e['type'] in ('contains', 'reads_namelist', 'registers_diag'):
                    return owner_module(e['src'])
        return None

    def page_name(mid):
        n = nodes[mid]
        name = n['name']
        if '@' in mid:
            name += '__' + n['file'].replace('/', '_').rsplit('.', 1)[0]
        return name + '.md'

    def link(nid, rel_from_modules=True):
        n = nodes.get(nid)
        if n is None:
            return '`%s`' % nid
        if n['kind'] in ('external', 'external_module', 'typebound', 'tracer'):
            return '`%s` (%s)' % (n['name'], n['kind'])
        m = owner_module(nid)
        label = n['name']
        if n['kind'] in ('subroutine', 'function', 'generic') and m:
            label = '%s::%s' % (nodes[m]['name'], n['name'])
        if m:
            return '[`%s`](%s)' % (label, page_name(m))
        return '`%s`' % label

    mods = [n for n in g['nodes'] if n['kind'] in ('module', 'program')]
    mods.sort(key=lambda n: (n['file'], n['name']))

    def procs_of(mid):
        res = []
        stack = [mid]
        while stack:
            x = stack.pop()
            for e in out_e[x]:
                if e['type'] == 'contains' and nodes[e['dst']]['kind'] in ('subroutine', 'function'):
                    res.append(e['dst'])
                    stack.append(e['dst'])
        return sorted(res, key=lambda p: nodes[p].get('line') or 0)

    for m in mods:
        mid = m['id']
        L = []
        L.append('# `%s` (%s)\n' % (m['name'], m['kind']))
        L.append('*Auto-generated by `build_graph.py`: do not edit by hand. Hand-written context lives in `../../subsystems/`.*\n')
        L.append('- **File:** `src/%s` (lines %s–%s)' % (m['file'], m.get('line'), m.get('end_line')))
        L.append('- **Builds:** %s' % (', '.join(m.get('builds') or []) or '_not in any path_names_'))
        fnode = nodes.get('file:' + m['file'], {})
        if fnode.get('cpp_flags'):
            L.append('- **CPP flags tested in file:** %s' % ', '.join('`%s`' % f for f in fnode['cpp_flags']))
        if m.get('cpp'):
            L.append('- **Whole module guarded by:** `%s`' % m['cpp'])
        if fnode.get('data_table'):
            L.append('- **Note:** data-table file (k-distribution coefficients); internals not indexed in detail.')
        L.append('')
        if m.get('description'):
            L.append('## Description (from source comments)\n')
            L.append(m['description'] + '\n')
        # uses
        uses = [e for e in out_e[mid] if e['type'] == 'uses']
        if uses:
            L.append('## Uses (module level)\n')
            L.append('| module | only | line | cpp |')
            L.append('|---|---|---|---|')
            for e in uses:
                only = ', '.join(e['only']) if e['only'] is not None else '*(all public)*'
                if e.get('renames'):
                    only += ' ; renames: ' + ', '.join('%s=>%s' % kv for kv in e['renames'].items())
                L.append('| %s | %s | %s | %s |' % (link(e['dst']), md_escape(only), e['line'], md_escape(e.get('cpp') or '')))
            L.append('')
        users = sorted(set(owner_module(e['src']) or e['src'] for e in in_e[mid] if e['type'] == 'uses'))
        if users:
            L.append('## Used by\n')
            L.append(', '.join(link(u) for u in users) + '\n')
        if m.get('public'):
            L.append('## Public names\n')
            L.append(', '.join('`%s`' % p for p in m['public']) + '\n')
        nmls = [e['dst'] for e in out_e[mid] if e['type'] == 'reads_namelist']
        for nn in nmls:
            n = nodes[nn]
            L.append('## Namelist `&%s` (line %s)\n' % (n['name'], n['line']))
            L.append('| variable | type | default |')
            L.append('|---|---|---|')
            for v in n['variables']:
                L.append('| `%s` | %s%s | %s |' % (v['name'], md_escape(v['type']),
                                                   md_escape(''.join(v['dims'])), md_escape(str(v['default']) if v['default'] is not None else '')))
            L.append('')
        gens = [e['dst'] for e in out_e[mid] if e['type'] == 'contains' and nodes[e['dst']]['kind'] == 'generic']
        if gens:
            L.append('## Generic interfaces\n')
            for gn in gens:
                L.append('- `%s` → %s' % (nodes[gn]['name'], ', '.join('`%s`' % s for s in nodes[gn]['specifics'])))
            L.append('')
        procs = procs_of(mid)
        if procs:
            L.append('## Procedures\n')
            for p in procs:
                n = nodes[p]
                args = ', '.join(a['name'] for a in n.get('args', []))
                L.append('### `%s` — %s%s (line %s)\n' % (n['name'], n['kind'], ' [public]' if n.get('public') else '', n.get('line')))
                if n.get('cpp'):
                    L.append('*Defined under CPP:* `%s`\n' % n['cpp'])
                if n.get('description'):
                    L.append('> ' + md_escape(n['description']) + '\n')
                if n.get('args'):
                    L.append('`%s(%s)`%s\n' % (n['name'], args, (' → `%s`' % n['result']) if n['kind'] == 'function' else ''))
                    L.append('| arg | type | intent | opt |')
                    L.append('|---|---|---|---|')
                    for a in n['args']:
                        L.append('| `%s` | %s | %s | %s |' % (a['name'], md_escape(a['type']), a['intent'], 'y' if a['optional'] else ''))
                    L.append('')
                callees = [e for e in out_e[p] if e['type'] == 'calls']
                if callees:
                    seen = OrderedDict()
                    for e in callees:
                        seen.setdefault(e['dst'], []).append(e)
                    items = []
                    for d, es in seen.items():
                        lines = ','.join(str(x['line']) for x in es[:6])
                        cpp = es[0].get('cpp')
                        items.append('%s (L%s%s)' % (link(d), lines, ('; cpp `%s`' % cpp) if cpp else ''))
                    if len(items) > 40:
                        items = items[:40] + ['… %d more (`query.py callees %s::%s`)' % (len(items) - 40, m['name'], n['name'])]
                    L.append('**Calls:** ' + '; '.join(items) + '\n')
                callers = [e for e in in_e[p] if e['type'] in ('calls', 'specific')]
                gen_callers = []
                for e in in_e[p]:
                    if e['type'] == 'specific':
                        gen_callers += [x for x in in_e[e['src']] if x['type'] == 'calls']
                allc = sorted(set(e['src'] for e in callers + gen_callers if e['type'] == 'calls'))
                if allc:
                    more = ''
                    if len(allc) > 25:
                        more = ' … and %d more (`query.py callers %s::%s`)' % (len(allc) - 25, m['name'], n['name'])
                    L.append('**Called by:** ' + ', '.join(link(c) for c in allc[:25]) + more + '\n')
        diags = [e['dst'] for x in [mid] + procs for e in out_e[x] if e['type'] == 'registers_diag']
        if diags:
            L.append('## Diagnostic fields registered (module name arg → diag_table)\n')
            L.append('| field | diag_table module | long_name | units | id var | data sent (send_data) | line |')
            L.append('|---|---|---|---|---|---|---|')
            for dn in diags:
                n = nodes[dn]
                sent = '; '.join('`%s`' % md_escape(s['data']) for s in n.get('sent_data', [])[:3])
                L.append('| `%s` | %s | %s | %s | %s | %s | %s |' % (
                    md_escape(n['name']), md_escape(n.get('diag_module') or n.get('module_arg')), md_escape(n.get('long_name')),
                    md_escape(n.get('units')), md_escape(n.get('id_var')), sent, n['line']))
            L.append('')
        pv = [v for v in m.get('public_variables', []) if 'parameter' in v['attrs'] or v['name'] in (m.get('public') or [])]
        if pv and len(pv) < 120:
            L.append('## Public module variables / parameters\n')
            L.append('| name | type | attrs | init |')
            L.append('|---|---|---|---|')
            for v in pv:
                L.append('| `%s` | %s | %s | %s |' % (v['name'], md_escape(v['type']), md_escape(', '.join(v['attrs'])), md_escape(str(v['init'])[:80] if v['init'] else '')))
            L.append('')
        with open(os.path.join(mdir, page_name(mid)), 'w') as fh:
            fh.write('\n'.join(L) + '\n')

    # ---- module index
    L = ['# Module index (auto-generated)\n',
         'Every Fortran module/program in `src/`, its file, line count and the build configurations '
         '(`src/extra/model/<build>/path_names`) that compile it. Click through for the per-module page.\n',
         '| module | file | lines | builds | description |', '|---|---|---|---|---|']
    for m in mods:
        fn = nodes.get('file:' + m['file'], {})
        L.append('| [`%s`](modules/%s) | `%s` | %s | %s | %s |' % (
            m['name'], page_name(m['id']), m['file'], fn.get('lines', ''), ', '.join(m.get('builds') or []) or '—',
            md_escape((m.get('description') or '')[:160])))
    open(os.path.join(gen, 'module_index.md'), 'w').write('\n'.join(L) + '\n')

    # ---- namelists
    L = ['# Namelist index (auto-generated)\n',
         'All `namelist /group/` statements. These groups are what the Python `Experiment.namelist` '
         '(f90nml) dict keys must match. Defaults are the initialisers in the module declaration '
         '(blank = set elsewhere / uninitialised).\n']
    for n in sorted(g['indexes']['namelists'], key=lambda x: x['group']):
        L.append('## `&%s` — module `%s` (`src/%s:%s`)\n' % (n['group'], n['module'], n['file'], n['line']))
        L.append('| variable | type | default |')
        L.append('|---|---|---|')
        for v in n['variables']:
            L.append('| `%s` | %s%s | %s |' % (v['name'], md_escape(v['type']), md_escape(''.join(v['dims'])),
                                               md_escape(str(v['default']) if v['default'] is not None else '')))
        L.append('')
    open(os.path.join(gen, 'namelists.md'), 'w').write('\n'.join(L) + '\n')

    # ---- diagnostics
    L = ['# Diagnostic field index (auto-generated)\n',
         'Every `register_diag_field` / `register_static_field` call. In a diag_table (Python `DiagTable.add_field(module, name)`) '
         'the *module* is the value of the first argument (usually a `mod_name` parameter of the module listed) and '
         'the *name* is the field. `data sent` shows the Fortran expression passed to `send_data` with the same id variable.\n',
         '| diag_table module | field | Fortran module | module arg | long_name | units | data sent | location |',
         '|---|---|---|---|---|---|---|---|']
    dn = [n for n in g['nodes'] if n['kind'] == 'diag_field']
    for n in sorted(dn, key=lambda x: (x.get('diag_module') or '~', x['name'] or '')):
        sent = '; '.join('`%s`' % md_escape(s['data']) for s in n.get('sent_data', [])[:2])
        L.append('| `%s` | `%s` | `%s` | %s | %s | %s | %s | `src/%s:%s` |' % (
            n.get('diag_module') or '?', md_escape(n['name']), n['module'], md_escape(n.get('module_arg')),
            md_escape(n.get('long_name')), md_escape(n.get('units')), sent, n['file'], n['line']))
    open(os.path.join(gen, 'diagnostics.md'), 'w').write('\n'.join(L) + '\n')

    # ---- builds
    meta = g['meta']
    L = ['# Build configurations (auto-generated)\n',
         'Each Python `CodeBase` subclass (`src/extra/python/isca/codebase.py`) compiles the files listed in '
         '`src/extra/model/<name>/path_names` with extra CPP flags. Base flags for all builds (compile.sh): '
         '`-Duse_libMPI -Duse_netCDF -Duse_LARGEFILE -DINTERNAL_FILE_NML -DOVERLOAD_C8`.\n',
         '| build | python class | executable | extra CPP flags | #files | field_table tracers |',
         '|---|---|---|---|---|---|']
    for b, d in meta['builds'].items():
        pc = d.get('python_codebase') or {}
        L.append('| `%s` | %s | %s | %s | %s | %s |' % (b, pc.get('class', ''), pc.get('executable', ''),
                                                      ' '.join(pc.get('flags', [])), d['n_files'], ', '.join(d['field_table_tracers'])))
    L.append('\n## Files listed in path_names but absent from the tree\n')
    for f in meta['missing_from_tree']:
        L.append('- `%s`' % f)
    L.append('\n## Module names defined in more than one file (resolved per build)\n')
    for k, v in sorted(meta['duplicate_modules'].items()):
        L.append('- `%s`: %s' % (k, ', '.join('`%s`' % x for x in v)))
    # per-build module membership matrix (top-level dirs)
    L.append('\n## Which build compiles which file (non-shared code)\n')
    blist = list(meta['builds'].keys())
    L.append('| file | ' + ' | '.join(blist) + ' |')
    L.append('|---|' + '---|' * len(blist))
    for n in sorted([n for n in g['nodes'] if n['kind'] == 'file' and not n.get('include_only')], key=lambda x: x['file']):
        if n['file'].startswith('shared/') or n.get('data_table') or '/rrtmg_' in n['file'] or 'gcm_model/modules' in n['file']:
            continue
        L.append('| `%s` | ' % n['file'] + ' | '.join('x' if b in n.get('builds', []) else '' for b in blist) + ' |')
    open(os.path.join(gen, 'builds.md'), 'w').write('\n'.join(L) + '\n')

    # ---- tracers & input files
    L = ['# Tracers queried by name (auto-generated)\n', '| tracer | module | procedure | location |', '|---|---|---|---|']
    for t in sorted(g['indexes']['tracers'], key=lambda x: x['tracer']):
        L.append('| `%s` | `%s` | `%s` | `src/%s:%s` |' % (t['tracer'], t['module'], t['procedure'], t['file'], t['line']))
    L += ['\n# Input / restart file names appearing as string literals\n', '| path | module | procedure | location |', '|---|---|---|---|']
    for t in sorted(g['indexes']['input_files'], key=lambda x: (x['module'], x['path'])):
        L.append('| `%s` | `%s` | `%s` | `src/%s:%s` |' % (md_escape(t['path']), t['module'], t['procedure'], t['file'], t['line']))
    open(os.path.join(gen, 'tracers_and_files.md'), 'w').write('\n'.join(L) + '\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--src', default=DEFAULT_SRC)
    ap.add_argument('--out', default=HERE)
    a = ap.parse_args()
    g = build(os.path.abspath(a.src))
    with open(os.path.join(a.out, 'graph.json'), 'w') as fh:
        json.dump(g, fh, indent=0, separators=(',', ':'))
    write_markdown(g, a.out)
    kinds = defaultdict(int)
    for n in g['nodes']:
        kinds[n['kind']] += 1
    ek = defaultdict(int)
    for e in g['edges']:
        ek[e['type']] += 1
    print('nodes:', dict(kinds))
    print('edges:', dict(ek))


if __name__ == '__main__':
    main()
