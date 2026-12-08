"""Independent acceptance checks for requirements omitted by the original suite."""
import argparse
import json
import re
import secrets
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import requests
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument('--base', required=True)
parser.add_argument('--output', required=True)
args = parser.parse_args()
base = args.base.rstrip('/') + '/index.php'
out = Path(args.output)
out.mkdir(parents=True, exist_ok=True)
checks = []


def check(name, ok):
    checks.append({'name': name, 'passed': bool(ok)})
    print(('PASS ' if ok else 'FAIL ') + name, flush=True)
    assert ok, name


def get(s, page, **kw):
    return s.get(base, params={'page': page, **kw}, timeout=30)


def post(s, action, data, files=None):
    page = 'login' if action == 'login' else 'dashboard'
    csrf = re.search(r'name="csrf" value="([a-f0-9]+)"', get(s, page).text)[1]
    return s.post(base + '?page=' + page, data={'action': action, 'csrf': csrf, **data}, files=files, timeout=30)


def login(name, password='123456a@A'):
    s = requests.Session()
    r = post(s, 'login', {'username': name, 'password': password})
    assert 'page=dashboard' in r.url
    return s


def rid(r):
    return int(parse_qs(urlparse(r.url).query)['id'][0])


try:
    teachers = [login('teacher1'), login('teacher2')]
    students = [login('student1'), login('student2')]
    t, t2 = teachers
    for i, actor in enumerate(teachers, 1):
        data = {'username': f'itest_full_{i}', 'full_name': 'ITEST Audit Student', 'email': f'itest_full_{i}@example.com', 'phone': '0901234567', 'password': '123456a@A'}
        r = post(actor, 'student_save', data)
        sid = rid(r)
        check(f'Teacher{i} creates all five required fields', all(v in r.text for v in [data['username'], data['full_name'], data['email'], data['phone']]))
        data.update(id=sid, username=f'itest_renamed_{i}', full_name='ITEST Updated Name', email=f'itest_updated_{i}@example.com', phone='0907654321', password='ChangedPass1@A')
        r = post(actor, 'student_save', data)
        check(f'Teacher{i} updates username, full name, email and phone', all(data[k] in r.text for k in ['username', 'full_name', 'email', 'phone']))
        changed = login(data['username'], data['password'])
        check(f'Teacher{i} password update allows new login', get(changed, 'profile').status_code == 200)
        r = post(actor, 'student_delete', {'id': sid})
        check(f'Teacher{i} deletes student', get(actor, 'user', id=sid).status_code == 404)

    for name, actor in zip(['teacher1', 'teacher2', 'student1', 'student2'], teachers + students):
        recipient = 4 if name != 'student2' else 1
        r = post(actor, 'message_save', {'recipient_id': recipient, 'body': 'ITEST Audit ' + name})
        mid = int(re.search(r'page=message-edit(?:&amp;|&)id=(\d+)', r.text)[1])
        check(name + ' can view other profile and send message', 'ITEST Audit ' + name in r.text)
        r = post(actor, 'message_save', {'id': mid, 'body': 'ITEST Edited ' + name})
        check(name + ' can edit own message', 'ITEST Edited ' + name in r.text)
        r = post(actor, 'message_delete', {'id': mid})
        check(name + ' can delete own message', 'ITEST Edited ' + name not in r.text)

    for filename in ['co dau tieng viet á.txt', 'hai  khoang trang.txt', 'dau-gach.txt', 'tac pham.pdf']:
        r = post(t2, 'challenge_create', {'title': 'ITEST Invalid Filename', 'hint': 'ITEST Hint for invalid file'}, {'file': (filename, 'A fresh text for validation.\n'.encode(), 'text/plain')})
        check('Challenge rejects invalid filename ' + filename, 'page=challenge-new' in r.url and 'class="alert error"' in r.text)

    answer = 'itest ' + secrets.token_hex(12)
    poem = 'ITEST Nội dung độc lập.\nMột lớp học đầy ước mơ.\n'
    r = post(t2, 'challenge_create', {'title': 'ITEST Teacher Two Challenge', 'hint': 'ITEST Challenge acceptance test hint'}, {'file': (answer + '.txt', poem.encode(), 'text/plain')})
    cid = rid(r)
    check('Teacher2 can create challenge', 'ITEST Teacher Two Challenge' in r.text)
    for i, s in enumerate(students, 1):
        r = get(s, 'challenge', id=cid)
        check(f'Student{i} sees hint without answer/content', 'ITEST Challenge acceptance test hint' in r.text and answer not in r.text and poem not in r.text)
        r = post(s, 'challenge_guess', {'challenge_id': cid, 'answer': 'sai dap an'})
        check(f'Student{i} incorrect answer has no content', 'Chưa chính xác' in r.text and poem not in r.text)
        r = post(s, 'challenge_guess', {'challenge_id': cid, 'answer': answer + '.txt'})
        check(f'Student{i} correct filename returns exact UTF-8 content', poem in r.text and 'Chính xác' in r.text)

    # Browser checks use actual application responses, plus representative screenshots.
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for role in ['teacher1', 'student1']:
            for width, height in [(390, 844), (1440, 960)]:
                context = browser.new_context(viewport={'width': width, 'height': height})
                page = context.new_page()
                errors = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.goto(base + '?page=login')
                page.get_by_label('Tên đăng nhập', exact=True).fill(role)
                page.get_by_label('Mật khẩu', exact=True).fill('123456a@A')
                page.get_by_role('button', name='Đăng nhập', exact=True).click()
                page.wait_for_url('**page=dashboard')
                for route in ['dashboard', 'users', 'profile', 'assignments', 'challenges']:
                    response = page.goto(base + '?page=' + route)
                    page.wait_for_load_state('networkidle')
                    check(f'Browser {role} {width}px {route}', response.status == 200 and not errors and page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
                    if route in ['dashboard', 'users']:
                        page.screenshot(path=str(out / f'{role}-{width}-{route}.png'), full_page=True)
                context.close()
        browser.close()
finally:
    (out / 'extended-audit.json').write_text(json.dumps({'base': args.base, 'passed': sum(c['passed'] for c in checks), 'total': len(checks), 'checks': checks}, ensure_ascii=False, indent=2), encoding='utf-8')
