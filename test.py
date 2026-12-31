"""Check an existing 全复码 PE ZIP; run librime only in a fresh temporary directory.

python test.py [path/to/CJIME.apk]    (Python 3.10+, PyYAML, RIME_DLL)
This simulates CJIME V2.8 routing, not Android touch events or key rendering.
"""
import argparse
import ctypes as c
import os
import string
import tempfile
from itertools import permutations
from contextlib import contextmanager
from pathlib import Path
from zipfile import ZipFile

import yaml


HERE = Path(__file__).resolve().parent
PACKAGE = HERE / 'package'
NAME = 'mortis_quanfu_pe'
DIGITS = NAME + '_digits'
ENTRIES = (NAME, NAME + '_plain', DIGITS, DIGITS + '_plain')
DOCS = NAME + '_docs'
NOTICES = ('LICENSE', 'SOURCES.md', 'LICENSE-jieba.txt', 'LICENSE-pypinyin.txt',
           'LICENSE-pinyin-data.txt', 'LICENSE-phrase-pinyin-data.txt',
           'LICENSE-Unicode.txt', 'LICENSE-GPL-3.0.txt', 'LICENSE-LGPL-3.0.txt')
PHRASE = '全复专属短语'
NUMBER_ROW = '1234567890'
COMPUTER = 'jsjLiLuanLi'
AI = 'rgznLenLongLiLeng'
EMPTY = ('', '', [])


def check_keyboard(config):
    layout = 'qwerty_mortis_quanfu_pe_hints'
    assert set(config) == {'keyboard'} and set(config['keyboard']) == {layout}
    section = config['keyboard'][layout]
    assert section['schemas'] == [NAME, DIGITS]
    assert section['geometry']['shift_key'] is True
    rows = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm']
    assert section['layout']['rows'] == [list(row) for row in rows]
    hints = dict(q='1声', w='2声', e='3声', r='4声', t='轻声', l='分韵', f='分段',
                 v='ü', z='zh', c='ch', s='sh')
    keys = section['keys']
    assert set(keys) == set(string.ascii_lowercase)
    for k, key in keys.items():
        expected = {'tap': {'label': k, 'value': k},
                    'long_press': {'display': 'bubble', 'values': [k, k.upper()]}}
        if k in hints:
            expected['swipe_up'] = {'label': hints[k], 'display': 'key', 'action': 'none'}
        assert key == expected, (k, key, expected)


def check_meta(obj, entry, version):
    meta = obj['schema']
    assert (meta['schema_id'], meta['version'], meta['language'], meta['input_scheme']) == (
        entry, version, 'zh', 'external'), (entry, meta)


def check_archive(root):
    schema = f'{NAME}.schema.yaml'
    version = yaml.safe_load((PACKAGE / schema).read_bytes())['schema']['version']
    archive = HERE / f'全复码-PE-{version}.zip'
    module = f'lua/{NAME}.lua'
    manual = f'{DOCS}/手机使用说明.md'
    runtime = [schema, f'{NAME}.txt', module, 'xime.custom.yaml', manual, f'{DOCS}/全复码配置.html',
               *(f'{DOCS}/{file}' for file in NOTICES)]
    generated = [f'{entry}.schema.yaml' for entry in ENTRIES[1:]]
    with ZipFile(archive) as z:
        assert z.testzip() is None
        assert sorted(z.namelist()) == sorted(runtime + generated), z.namelist()
        for file in runtime:
            data = z.read(file)
            assert data and data == (PACKAGE / file).read_bytes(), file
        for file in (module, manual):
            assert version in z.read(file).decode('utf-8-sig').splitlines()[0], file
        for entry in ENTRIES:
            obj = yaml.safe_load(z.read(f'{entry}.schema.yaml'))
            check_meta(obj, entry, version)
            if entry != NAME:
                assert obj['__include'] == NAME + '.schema:/', entry
        check_keyboard(yaml.safe_load(z.read('xime.custom.yaml')))
        z.extractall(root)
    print(archive.name, 'CRC, files, licences, 4 entries, keyboard and plain isolation PASS', flush=True)
    return version


def prepare_host(root, apk):
    # Only copy the CJ dictionaries and referenced configuration, never user data.
    with ZipFile(apk) as z:
        for file in z.namelist():
            if not ((file.startswith('assets/rime_ice/') and
                     file.endswith(('.dict.yaml', '/rime_ice.schema.yaml', '/symbols_v.yaml')))
                    or file == 'assets/rime_chinese/cyime_particle_shortcuts.yaml'):
                continue
            target = (root / file.split('/', 2)[2]).resolve()
            if not target.is_relative_to(root) or target.exists():
                raise ValueError(f'Unexpected APK resource: {file}')
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(z.read(file))
    for file in ('rime_ice.dict.yaml', 'rime_ice.schema.yaml'):
        assert (root / file).is_file(), (apk, file)
    defaults = {'config_version': '1', 'schema_list': [{'schema': e} for e in ENTRIES],
                'punctuator': {'full_shape': {}, 'half_shape': {',': '，', '.': '。'}}}
    (root / 'default.yaml').write_text(yaml.safe_dump(defaults, allow_unicode=True), encoding='utf8')
    (root / 'custom_phrase.txt').write_text(f'{PHRASE}\tceshi\t500\n', encoding='utf8')


def forwarded(kind, alphabet, select):
    # CJIME V2.8 reserves native selection keys and falls back to all ten if empty.
    if kind != 'external':
        return ''
    return ''.join(d for d in NUMBER_ROW if d in alphabet and d not in (select or NUMBER_ROW))


def check_compiled(root, version):
    main = None
    for entry in ENTRIES:
        files = [root / folder / f'{entry}.schema.yaml' for folder in ('build', 'test')]
        path = next((p for p in files if p.is_file()), None)
        assert path, (entry, 'librime did not compile schema')
        raw = path.read_text('utf-8-sig')
        config = yaml.safe_load(raw)
        check_meta(config, entry, version)
        if main is None:
            main = config
        for section in ('engine', 'speller', 'menu', 'translator', 'custom_phrase', 'switches'):
            assert config[section] == main[section], (entry, section)
        assert config['engine']['processors'][0] == f'lua_processor@*{NAME}*P', entry
        assert f'lua_translator@*{NAME}*T' in config['engine']['translators'], entry
        switches = {s['name']: s.get('reset') for s in config['switches']}
        for option in ('normal', 'private', 'manual', 'context', 'local','fuzzy','second_aux'):
            assert switches[NAME + '_' + option] is None, (entry, option)
        assert config['translator']['prism'] == NAME and config['translator']['dictionary'] == 'rime_ice'
        assert config['custom_phrase']['user_dict'] == 'custom_phrase'
        assert 'cylm_model.lm' in raw and 't9_rerank' in raw, entry
        alphabet = config['speller']['alphabet']
        assert set(string.ascii_letters + NUMBER_ROW + '|') <= set(alphabet), entry
        menu = config['menu']
        select = menu['alternative_select_keys']
        assert menu['page_size'] == 5 and select == '!@#$%', entry
        assert not forwarded('double_pinyin', alphabet, select) and not forwarded('external', alphabet, '')
        assert forwarded('external', alphabet, '12345') == '67890'
        assert forwarded(config['schema']['input_scheme'], alphabet, select) == NUMBER_ROW, entry
    print('Compiled schema inheritance, Lua routing and CJIME V2.8 digit simulation PASS', flush=True)


# librime C API. Keep the pointer-sized session id intact on 64-bit Windows.
I, S, V = c.c_int, c.c_char_p, c.c_void_p


class Traits(c.Structure):
    _fields_ = [('size', I)] + [(key, S) for key in ('shared', 'user', 'dist', 'code', 'version', 'app')] + [
        ('modules', V), ('level', I), ('log', S), ('prebuilt', S), ('staging', S)]


class Candidate(c.Structure):
    _fields_ = [('text', S), ('comment', S), ('reserved', V)]


class Context(c.Structure):
    _fields_ = [('size', I), ('length', I), ('cursor', I), ('start', I), ('end', I), ('preedit', S),
                ('page_size', I), ('page', I), ('last', I), ('index', I), ('count', I),
                ('candidates', c.POINTER(Candidate)), ('keys', S), ('preview', S), ('labels', V)]


class Commit(c.Structure):
    _fields_ = [('size', I), ('text', S)]


@contextmanager
def isolated(root):
    dll = os.environ.get('RIME_DLL', r'C:\Program Files\Rime\weasel-0.18.0\rime.dll')
    lib = c.CDLL(dll)
    lib.RimeCreateSession.restype = V
    old = Path.cwd()
    os.chdir(root)
    try:
        traits = Traits(c.sizeof(Traits) - 4, bytes(root), bytes(root), b'Test', b'test', b'1',
                        b'rime.test', None, 2, b'')
        lib.RimeSetup(c.byref(traits))
        lib.RimeInitialize(c.byref(traits))
        try:
            lib.RimeStartMaintenance(1)
            lib.RimeJoinMaintenanceThread()
            sid = V(lib.RimeCreateSession())
            assert sid.value, 'Cannot create Rime session'
            try:
                yield Session(lib, sid)
            finally:
                lib.RimeDestroySession(sid)
        finally:
            lib.RimeFinalize()
    finally:
        os.chdir(old)


# Test notation: Ctrl+backslash, Ctrl+J, Ctrl+semicolon, Down and Shift+Tab.
SPECIAL = {'`': (92, 4), '!': (106, 4), '@': (59, 4), '_': (0xff54, 0), '~': (0xff09, 1),
           '\t': (0xff09, 0), '\b': (0xff08, 0), '\r': (0xff0d, 0), '\x1b': (0xff1b, 0)}
CAPS = (lambda ch: (ord(ch), 0), lambda ch: (ord(ch.lower()), 1), lambda ch: (ord(ch), 1))


class Session:
    def __init__(self, lib, sid):
        self.lib, self.sid = lib, sid

    def select(self, entry):
        self.lib.RimeClearComposition(self.sid)
        assert self.lib.RimeSelectSchema(self.sid, entry.encode()), entry
        self.option('private', True)

    def option(self, key, on):
        self.lib.RimeSetOption(self.sid, f'{NAME}_{key}'.encode(), int(on))

    def view(self):
        ctx = Context(c.sizeof(Context) - 4)
        assert self.lib.RimeGetContext(self.sid, c.byref(ctx))
        try:
            return (ctx.preedit or b'').decode(), [ctx.candidates[i].text.decode() for i in range(ctx.count)]
        finally:
            self.lib.RimeFreeContext(c.byref(ctx))

    def commit(self):
        co = Commit(c.sizeof(Commit) - 4)
        if not self.lib.RimeGetCommit(self.sid, c.byref(co)):
            return ''
        try:
            return co.text.decode()
        finally:
            self.lib.RimeFreeCommit(c.byref(co))

    def tap(self, index):
        assert self.lib.RimeSelectCandidateOnCurrentPage(self.sid, index), (index, self.view())
        return self.commit()

    def send(self, keys, clear=True, uppercase=CAPS[-1]):
        if clear:
            self.lib.RimeClearComposition(self.sid)
        text = ''
        for ch in keys:
            code, mask = uppercase(ch) if ch.isupper() else SPECIAL.get(ch, (ord(ch), 0))
            self.lib.RimeProcessKey(self.sid, code, mask)
            text += self.commit()
        return text, *self.view()

    def choose(self, code, word):
        result = self.send(code)
        assert not result[0] and word in result[2], (code, word, result)
        selected = self.send(str(result[2].index(word) + 1), clear=False)
        assert selected == (word, '', []), (code, word, selected)


def check_return_edit(s, entry):
    send = s.send
    for local in (True, False):
        s.option('local', local)
        for start in ('an', 'n'):
            prefix = 'adlaL' + start
            for i, suffix in enumerate(('', 'Le', 'LeLi'), 1):
                text, pre, page = send(prefix + suffix)
                assert not text and page and '分段' not in pre and f'补韵 {i}/4' in pre, (entry, pre, page)
            for last in ('an', 'n'):
                code = prefix + 'LeLiL' + last
                s.choose(code, '安德里安')
                assert send(code + '6786')[2][0] == '安德里安'
        # Selecting a prefix from the implicit menu activates the picker too.
        code = 'adlaLanLeLi'
        page = send(code)[2]
        assert '安德里' in page and not s.tap(page.index('安德里'))
        assert send('anQ', clear=False)[1].startswith('安德里')
        assert s.tap(s.view()[1].index('安')) == '安德里安'
        for form in CAPS:
            assert send('adlaFanLeLi1Lan61', uppercase=form) == ('安德里安', '', [])
            assert send('adlaLnLeLiF1nQ1', uppercase=form) == ('安德里安', '', [])
        # Every accepted key, including an explicit L and a prefix choice,
        # must undo individually; no commit until the last selection.
        edit = 'adlaFanLeLi1LanQ'
        states = [send(edit[:i]) for i in range(5, len(edit)+1)]
        assert all(not t and '分段' in p and w for t, p, w in states), states
        assert all(states[i] != states[i-1] for i in range(1, len(states))), states
        for expected in reversed(states[:-1]):
            assert send('\b', clear=False) == expected, (entry, expected, s.view())
        assert send(edit+'F') == send('adla') and send(edit+'\x1b') == EMPTY
        # Select two positions before any finals for the remainder. The next
        # L, lowercase letters and tone must address only positions 3 and 4.
        code = 'rgznLenLongF'
        page = send(code)[2]
        assert '人工' in page and not s.tap(page.index('人工')), (entry, page)
        assert send('iLengR', clear=False)[1].startswith('人工')
        assert s.tap(s.view()[1].index('智能')) == '人工智能'
        assert send('rgznLenLongF1LiLengR1') == ('人工智能', '', [])
    s.option('local', False)
    print(entry, 'unknown word, implicit progress, editable picker, taps and ordered undo PASS', flush=True)


def check_pure(s, entry):
    send = s.send
    for local in (True, False):
        s.option('local', local)
        for raw in ('ma', 'ni', 'an', 'shi', 'xian', 'nih', 'nihao', 'ceshi',
                    'dabuchu', 'jisuanji', 'quanfuma', 'rengongzhineng', 'wusongpinyin'):
            text, pre, page = send(raw)
            assert not text and '全拼' not in pre, (entry, raw, text, pre)
            assert PHRASE not in page and all(0 < len(w) <= len(raw) for w in page), (entry, raw, page)
            if set(raw) & set('iuv'):
                assert not page, (entry, raw, page)
        assert send('ma')[2] and all(len(w)==2 for w in send('ma6')[2])
        assert all(len(w)==1 for w in send('mLa')[2])
        # Syllabifiable ma is still two independent positions in the picker.
        text, pre, page = send('maF')
        assert not text and '分段 1/2' in pre and page, (entry, pre, page)
        assert '分段 2/2' in send('maF1')[1]
        assert '分段 1/4' not in send('rengongzhinengF')[1]
        assert '全复码' not in send('quanfuma')[2]
        assert '全复码' in send('`', clear=False)[2]
        assert '全复码' not in send('`', clear=False)[2]
        s.option('normal', True)
        s.choose('quanfuma', '全复码')
        s.choose('jisuanji', '计算机')
        assert send('ma')[2] and all(len(w)==1 for w in send('ma')[2])
        assert (PHRASE in send('ceshi')[2]) == (not local)
        s.option('normal', False)
        assert PHRASE not in send('ceshi')[2]
    print(entry, 'pure return vs explicitly selected full pinyin, local and host PASS', flush=True)


def long_initials(s, entry):
    raw = ('qfmjsjrgznabcdefg' * 16)[:257]
    for local in (True, False):
        s.option('local', local)
        for head in 'abcdefghjklmnopqrstwxyz':
            text, pre, page = s.send(head)
            assert not text and page and all(page), (head, pre, page)
        assert s.send('qfmjsj')[2][0] == '全复码'
        assert s.tap(0) == '全复码' and '〔jsj〕' in s.view()[0]
        s.send('')
        for i, ch in enumerate(raw, 1):
            text, pre, page = s.send(ch, clear=False)
            assert not text and raw[:i] in pre and page and all(page), (entry, i, pre, page)
            if i in (17, 33, 257):
                assert '前段' in pre and page[0] == '全复码', (i, pre, page)
                back = s.send('\b', clear=False)
                assert not back[0] and raw[:i-1] in back[1] and back[2], (i, back)
                assert s.send(ch, clear=False) == (text, pre, page)
        for pick in ('1', ' ', None):
            s.send(raw)
            text = s.tap(0) if pick is None else s.send(pick, clear=False)[0]
            pre, page = s.view()
            assert text == '全复码' and pre.endswith(raw[3:]) and page[0] == '计算机', (pick, text, pre, page)
            assert s.send('b\b', clear=False) == ('', pre, page)
            assert s.tap(0) == '计算机'
    print(entry, 'Initials 1..257, backspace, prefix number, space and tap PASS', flush=True)


def check_entry(s, entry):
    s.select(entry)
    send = s.send
    check_pure(s, entry)
    long_initials(s, entry)
    for raw in ('qfm', 'qfmLuanLuLa'):
        s.choose(raw, '全复码')
    assert send(COMPUTER + 'w')[:2] == ('计算机', '〔w〕 · 首字母')
    for d in NUMBER_ROW:
        text, pre, page = send(d)
        assert not pre and not page and text in ('', d), (entry, d, text, pre, page)
    for raw in ('mLa', 'mLa='):
        page = send(raw)[2]
        assert len(page) == 5, (entry, raw, page)
        for i, word in enumerate(page, 1):
            assert send(raw + str(i)) == (word, '', []), (entry, raw, i, word)
    assert send('mLa=-') == send('mLa') != send('mLa=')
    for i, (digit, cap, sym) in enumerate(zip('67890', 'QWERT', "';/.,", strict=True), 1):
        expected = send('mLa' + digit)
        assert not expected[0] and f'〔{i}〕' in expected[1] and expected[2], (entry, digit, expected)
        assert send('mLa' + sym) == expected, (entry, sym)
        for form in CAPS:
            assert send('mLa' + cap, uppercase=form) == expected, (entry, cap, form(cap))
    pc = AI.replace('L', '\t')
    assert send(pc + '~191') == ('人工智能', '', [])
    for form in CAPS:
        assert send(AI, uppercase=form) == send(pc), entry
        assert send(AI + 'F1R1', uppercase=form) == ('人工智能', '', []), (entry, form('F'))
    expected = send(COMPUTER + '996')
    assert expected[2][0] == '计算机' and expected == send(COMPUTER + 'RRQ') == send(COMPUTER + "..'")
    assert send(COMPUTER + 'R9Q\b') == send(COMPUTER + '99')
    assert send(AI + 'F19\b') == send(AI + 'F1') and send(AI + 'F1\b') == send(AI + 'F')
    assert send(AI + 'F1\x1b') == EMPTY and send(AI + 'FF') == send(AI)
    assert send(AI + 'F')[2][0] == '人工'
    assert not s.tap(0) and s.view()[0].startswith('人工'), (entry, s.view())
    assert send('R', clear=False)[2][0] == '智能'
    assert s.tap(0) == '人工智能' and s.view() == ('', []), (entry, s.view())
    check_return_edit(s, entry)
    print(entry, 'digits, uppercase events, Tab/L, Shift+Tab/F, taps, undo PASS', flush=True)


def check_core(s):
    s.select(NAME)
    s.option('local', True)
    send = s.send
    assert not s.lib.RimeProcessKey(s.sid, 0xff09, 0)
    assert send('.')[0] == '。' and send(',')[0] == '，'
    for code, word in [('qfm', '全复码'), ('qfmLuan', '全复码'), ('qfmLuanLuLa', '全复码'),
                       ('jsj', '计算机'), (COMPUTER, '计算机'),
                       ('dlLuLi', '独立'), ('dlLuiLi', '对立'),
                       ('zgLongLuo', '中国'), ('zgLhongLuo', '中国'), ('xaLiLan', '西安'),
                       ('neLvLer', '女儿'), ('hxLaiLing', '还行'), ('bsLuLang', '补上'),
                       (AI, '人工智能'), ('nhmLiLaoLa880', '你好吗'),
                       ('dbcLaLuLu', '打不出'), ('szyLiLeLang', '是这样')]:
        s.choose(code, word)
    assert '对立' not in send('dlLuL')[2] and '独立' not in send('dlLuiL')[2]
    assert send('dlLuL\b') == send('dlLLu') == send('dlLu') != send('dl|u')
    assert send('dlLuLiL') == send('dlLuLi')
    assert send('rgznL7697enLongLiLeng') == send(AI + '7697')
    assert send('rgznL7697en\b') == send('rgznL7697e')
    assert send(COMPUTER + '[')[0] == '计' and send(COMPUTER + ']')[0] == '机'
    assert send(AI + '~ . ') == send(AI + 'F1R1') == ('人工智能', '', [])
    assert not send('dlLuiLian')[0]
    assert send(COMPUTER + 'w')[0] == '计算机' and send(COMPUTER + 'w')[1].startswith('〔w〕')
    assert send('jsjB')[0] and '〔b〕' in send('jsjB')[1]
    s.option('manual', True)
    assert not send(COMPUTER + 'w')[0]
    s.option('manual', False)
    assert send('`nih')[2][0] == '你好' and not send('nh')[2]
    assert send('rengongzhineng~191')[0] == '人工智能'
    assert send('`nh')[2]
    print('Local full pinyin, initials, variable finals, zero initials, ü, combinations, PC shortcuts PASS', flush=True)


def check_host(s):
    s.option('normal', True)
    s.option('local', False)
    s.choose('ceshi', PHRASE)
    s.option('local', True)
    assert PHRASE not in s.send('ceshi')[2]
    s.choose('jisuanji', '计算机')
    s.option('local', False)
    s.choose('ceshi', PHRASE)
    # Match by text, never by a particular APK's candidate order. Exclude words
    # that the local sentence combiner can already produce on its own.
    for code, word in [('wusongpinyin', '雾凇拼音'), ('xiaolanghao', '小狼毫'),
                       ('shuangpin', '双拼'), ('jiansuji', '减速机')]:
        s.option('local', True)
        if word in s.send(code)[2]:
            continue
        s.option('local', False)
        if word in s.send(code)[2]:
            s.choose(code, word)
            if word == '雾凇拼音':
                s.option('normal', False)
                s.choose('wspyLuLongLinLin', word)
            print('CJIME expansion, custom phrase and local isolation PASS:', word, flush=True)
            break
    else:
        raise AssertionError('No distinct rime_ice result found in ordinary full pinyin')
    s.option('normal', False)


def check_learning(s, root):
    send = s.send
    def records_written():
        return [p for p in root.glob(f'{NAME}.*.txt') if p.name!=NAME+'.options.txt']
    assert not records_written(), 'private mode wrote personal records'
    s.option('local', True)
    s.option('private', False)
    s.lib.RimeSetOption(s.sid, b'_cyime_incognito', 1)
    page = send('mLa')[2]
    assert send('mLa2')[0] == page[1] and send('mLa')[2] == page
    assert send('mLa_@')[2] == page
    assert send(AI + 'F1R1')[0] == '人工智能'
    assert not records_written(), 'CJIME incognito wrote personal records'
    s.lib.RimeSetOption(s.sid, b'_cyime_incognito', 0)
    assert send('adlaFanLeLi1LanQ\x1b') == EMPTY
    assert not records_written(), 'cancelled picker learned'
    assert send('adlaFanLeLi1LanQ1') == ('安德里安', '', [])
    assert "an'de'li'an 1231 安德里安 1" in (root / f'{NAME}.words.txt').read_text('utf8')
    assert send('adla')[2][0] == '安德里安'
    second = send('mLa')[2][1]
    assert send('mLa2')[0] == second and send('mLa')[2][0] == second
    assert second not in send('ma')[2]
    assert second in (root / f'{NAME}.learn.txt').read_text('utf8')
    initial = send('hxLaiLing')[2]
    assert send('hxLaiLing_@')[2][0] == initial[1]
    assert send('hxLaiLing@')[2] == initial
    assert initial[1] in (root / f'{NAME}.pins.txt').read_text('utf8')
    s.choose('rgLenLong', '人工')
    assert send('znLiLeng')[2][0] == '智能'
    s.option('context', False)
    assert send('znLiLeng')[2][0] == '只能'
    s.choose('dbcLaLuLu', '打不出')
    assert '打不出' in send('dbc')[2] and '打不出' in send('`dabuchu')[2]
    send('`')
    s.choose('qfmLuanLuLa', '全复码')
    s.choose(COMPUTER, '计算机')
    send('!', clear=False)
    assert send('qfmjsjF')[2][0] == '全复码'
    assert send(AI + 'F1R1')[0] == '人工智能'
    records = (root / f'{NAME}.words.txt').read_text('utf8')
    assert all(word in records for word in ('打不出', '全复码计算机', '人工智能'))
    for entry in ENTRIES[1:] + (NAME,):
        s.select(entry)
        s.option('local', True)
        assert send('mLa')[2][0] == second, entry
        assert '全复码计算机' not in send('quanfumajisuanji')[2]
        assert send('qfmjsj')[2][0] == '全复码计算机', entry
    assert not list(root.glob('mortis_quanfu.*.txt')), 'PC data prefix leaked'
    print('Private + CJIME incognito, learning, pin/unpin, context, Ctrl+J and 4-entry sharing PASS')


def integrated(s,root):
    opts=dict(normal=True,manual=True,context=False,private=True,local=True,fuzzy=True,second_aux=True)
    def get(k):return bool(s.lib.RimeGetOption(s.sid,(NAME+'_'+k).encode()))
    for entry in ENTRIES:
        for k,v in opts.items():s.option(k,v)
        s.lib.RimeClearComposition(s.sid)
        assert s.lib.RimeSelectSchema(s.sid,entry.encode())
        assert all(get(k)==v for k,v in opts.items()),entry
        assert s.send('lihao')[2][:2] == ['你好', '利好']
        assert s.send('zaoyuan')[2][:2] == ['枣园', '招远']
        assert s.send('zhaoyuan')[2][:2] == ['招远', '枣园']
        s.choose('lihao','你好');s.option('normal',False)
        assert s.send('lhLiLao')[2][:2] == ['你好', '利好']
        for auto in (False, True):
            s.option('second_aux', auto)
            for order in permutations(('i', 'Yu', 'R')):
                for start in ('jsjL', 'jsjF'):
                    raw = start + ''.join(order)
                    text, pre, page = s.send(raw)
                    assert not text and '1:YU' in pre and '4' in pre and 'i' in pre and page[0] == ('计算' if 'F' in start else '计算机'), (raw, pre, page)
                    assert s.send('\b', clear=False) == s.send(raw[:-1]), raw
            for form in CAPS:
                assert s.send('jsjLiYuRLuanVcRLiMjQ1', uppercase=form) == ('计算机', '', [])
                assert s.send('rgznFPdWenLQHhong1OvRiLSbWeng1', uppercase=form) == ('人工智能', '', [])
        print(entry, 'Six tone/final/shape orders, Shift once, undo, fuzzy frequency and exact ties PASS')
        s.choose('jsjLiyuLuanvcLimj','计算机');s.option('second_aux',False)
        for local in (True,False):
            s.option('local',local)
            s.choose('jsjLYU','计算机');s.choose('jsjLi:yu:LuanVCLiMJ','计算机')
            assert '计算机' not in s.send('jsjLiYX')[2]
            s.choose('jsjLiYX\bU','计算机');s.choose('lhLi:re:Lao88','你好')
            page=s.send('rgzlFen:pd:Long:hh:')[2]
            assert '人工' in page and not s.tap(page.index('人工'))
            assert '智能' in s.send('i:ov:Leng:sb:9',clear=False)[2],s.view()
            s.option('fuzzy',False);assert '智能' not in s.view()[1],s.view()
            s.option('fuzzy',True);assert s.tap(s.view()[1].index('智能'))=='人工智能'
    (root/(NAME+'.settings.txt')).write_text('aux 计 yj\nfuzzy en_eng\n',encoding='utf8')
    s.select(NAME);s.choose('jsjLYJ','计算机')
    assert '计算机' not in s.send('jsjLYU')[2]
    s.choose('rgLengLong','人工')
    assert '你好' not in s.send('lhLi:re:Lao')[2]
    assert set((root/(NAME+'.options.txt')).read_text().splitlines())=={NAME+'_'+k+' '+str(int(get(k))) for k in opts}
    print('All 4 entries: option sharing, fuzzy + shape, tap, host isolation and overrides PASS')


def main():
    if not __debug__:
        raise SystemExit('Run without -O: these tests require assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('apk', nargs='?', type=Path, default=Path.home() / 'Downloads' / 'base.apk')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='quanfu_pe_') as temp:
        root = Path(temp).resolve()
        version = check_archive(root)
        prepare_host(root, args.apk)
        with isolated(root) as s:
            check_compiled(root, version)
            for entry in ENTRIES:
                check_entry(s, entry)
            check_core(s)
            check_host(s)
            check_learning(s, root)
            integrated(s,root)
    print('PASS 全复码 PE', version, 'ZIP + isolated librime; Android touch/rendering not tested')


if __name__ == '__main__':
    main()
