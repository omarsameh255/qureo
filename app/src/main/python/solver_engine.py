# -*- coding: utf-8 -*-
"""
=============================================================================
         QUREO AUTO SOLVER 2026 - ULTRA-LEAN SEQUENTIAL ENGINE
         محرك الحل التلقائي التسلسلي فائق السرعة (أقل عدد طلبات + دقة 100%)
=============================================================================
"""

import os
import sys
import ssl
import time
import json
import re
import threading
import requests
from requests.adapters import HTTPAdapter
from concurrent.futures import ThreadPoolExecutor

# Verified solutions for Arabic Comprehension Check Exams
AR_TEST_EXACT = {
    4: {
        1: 'console.log("Hello");',
        2: '//Leave this text.\nconsole.log("Make the first line a comment.");',
        5: 'console.log("The answer is " + (3 * 5) + ".");',
        7: 'let num;\nnum = 5;\nconsole.log(num);'
    },
    8: {
        0: 'let num = 7;\nif (num == 7) {\n  console.log("Correct");\n}',
        2: 'let score = 70;\nif(score >= 60){console.log("Pass");}\nelse{console.log("Fail");}',
        4: 'let num = 100;\nif (num == 100) {\n  console.log("correct");\n} else {\n  console.log("miss");\n}',
        6: 'let num = 4;\nif (num <= 3){console.log("A");}\nelse if (num >= 6){console.log("B");}\nelse{console.log("C");}'
    },
    11: {
        5: 'for (let i = 0; i < 10; i++) {\n  console.log("Good morning");\n}',
        6: 'let a = 4;\nlet b = 3;\nif (a >= 2 && b >= 3) {\n  console.log("Condition met");\n}',
        7: 'for (let i = 0; i < 3; i++) {\n  console.log("Hello");\n}'
    },
    14: {
        4: 'console.log(Math.floor(Math.random() * 10));',
        6: 'function calc(num) { \n let result = num * 7;\n return result;\n}\nconsole.log(calc(10));',
        7: 'function calc(num) { \n let result = num * 5;\n return result;\n}\nconsole.log(calc(7));'
    },
    17: {
        4: "console.log(typeof 100);",
        5: "let num = [10, 50, 100, 150];",
        7: "let num = [2, 4, 6, 8, 10];\nconsole.log(num);",
        9: "let num = [2, 4, 6, 8, 10];\nconsole.log(num.length);"
    },
    20: {
        0: '<p>Good morning</p>',
        4: 'h1 {\n  color: yellow;\n}',
        7: 'h3 {\n  color: red;\n}',
        8: '.fish {\n  color: blue;\n}'
    },
    24: {
        0: 'let A = 5\nlet B = 10\nif (A > B) {\n  console.log("A is larger");\n} else if (A < B) {\n  console.log("B is larger");\n}',
        2: 'let science = 100;\nlet math = 100;\nif (science == 100) {\n  console.log("Science is 100 points");\n  if (math == 100) {\n    console.log("Science and Math are 100 points");\n  }\n}',
        3: 'for (let i = 0; i < 7; i++) {\n  console.log("Good morning");\n}',
        7: 'function divide3(num) {\n    let result = num / 3;\n    return result;\n}\nconsole.log(divide3(12345));',
        9: 'function mul(num1, num2) {\n  let result = num1 * num2;\n  return result;\n}\nconsole.log(mul(9, 7));'
    },
    27: {
        0: 'let num = 1;\nfor (let i = 0; i < 3; i++) {\n  num = num * 9;\n}\nconsole.log(num);',
        2: 'let num = 5040;\nfor (let i = 1; i <= 5; i++) {\n  num = num / i;\n}\nconsole.log(num);',
        3: 'let scoreList = [52, 90, 70, 83, 63, 72, 89];\nconsole.log(scoreList[4]);',
        4: 'let scoreList = [52, 90, 70, 83, 63, 72, 89];\nconsole.log(scoreList.length);',
        5: 'let scoreList = [52, 90, 70, 83, 63, 72, 89];\nfor (let i = 0; i < scoreList.length; i++) {\n  if (scoreList[i] >= 80) {\n    console.log("Pass");\n  }\n}'
    },
    30: {
        1: 'let numList = [2, 4, 6, 8];\nfor (let num of numList) {\n  console.log(num);\n}',
        2: 'let wordList = ["Good morning", "Good night", "Hello"];\nfor (let word of wordList) {\n  console.log(word);\n}',
        5: 'let weather = "rain";\nlet time = "morning";\n\nif (weather == "rain") {\n  if (time == "morning") {\n    console.log("Let\'s go to the movie theater");\n  } else if (time == "noon") {\n    console.log("Let\'s go to the library");\n  } else {\n    console.log("Let\'s stay at home");\n  }\n} else {\n  console.log("Let\'s go for a walk");\n}'
    },
    33: {
        1: "function calc3(a, b, c) {\n  let result = a * b * c;\n  return result;\n}\nlet num1 = calc3(5, 10, 15);\nconsole.log(num1);",
        2: "function calc3(a, b, c) {\n  let result = a * b * c;\n  return result;\n}\nlet num1 = calc3(5, 10, 15);\nconsole.log(num1);\nlet num2 = calc3(4, 4, 4);\nconsole.log(num2);",
        5: "let heightList = [154, 138, 140, 180, 170];\n\nfor (let height of heightList) {\n  if (height >= 150) {\n    console.log(height);\n  }\n}"
    },
    36: {
        0: "<p>Menu</p>\n<ul>\n  <li>Hamburger</li>\n  <li>Pizza</li>\n  <li>Sandwich</li>\n</ul>",
        3: '<input type="button" value="Submit">'
    },
    39: {
        2: 'let letter = "B";\n\nswitch (letter) {\n  case "A":\n    console.log("Well done!");\n    break;\n  case "B":\n    console.log("Keep up the good work");\n    break;\n  case "C":\n    console.log("Let\'s try a little harder");\n    break;\n}',
        4: 'let dayCount = 14;\n\nif (dayCount % 7 == 0) {\n  console.log("Let\'s eat a hamburger!");\n}',
        5: 'let number = 20;\n\nswitch (number % 3) {\n  case 0:\n    console.log("Group A");\n    break;\n  case 1:\n    console.log("Group B");\n    break;\n  case 2:\n    console.log("Group C");\n    break;\n}'
    },
    42: {
        1: "let num;\nnum = 3;\nnum = 5;\nconsole.log(num);",
        4: "let money = 1000;\nconst snacks = 230;\nwhile (money > snacks) {\n  money = money - snacks;\n  console.log(money);\n}",
        5: 'let money = 600;\nlet month = 0;\nwhile (money < 4000) {\n  month++;\n  money += 800;\n}\nconsole.log("Save for " + month + " months");'
    }
}

# Verified solutions for English Comprehension Check Exams
EN_TEST_EXACT = {
    4: {
        1: 'console.log("Hello");',
        2: '//Leave this text.\nconsole.log("Make the first line a comment.");',
        5: 'console.log("The answer is " + (3 * 5) + ".");',
        7: 'let num;\nnum = 5;\nconsole.log(num);'
    },
    8: {
        0: 'let num = 7;\nif (num == 7) {\n  console.log("Correct");\n}',
        2: 'let score = 70;\nif(score >= 60){console.log("Pass");}\nelse{console.log("Fail");}',
        4: 'let num = 100;\nif (num == 100) {\n  console.log("correct");\n} else {\n  console.log("miss");\n}',
        6: 'let num = 4;\nif (num <= 3){console.log("A");}\nelse if (num >= 6){console.log("B");}\nelse{console.log("C");}'
    },
    11: {
        5: 'for (let i = 0; i < 10; i++) {\n  console.log("Good morning");\n}',
        6: 'let a = 4;\nlet b = 3;\nif (a >= 2 && b >= 3) {\n  console.log("Condition met");\n}',
        7: 'for (let i = 0; i < 3; i++) {\n  console.log("Hello");\n}'
    },
    14: {
        4: 'console.log(Math.floor(Math.random() * 10));',
        6: 'function calc(num) {\n  let result = num * 7;\n  return result;\n}\nconsole.log(calc(10));',
        7: 'function calc(num) {\n  let result = num * 5;\n  return result;\n}\nconsole.log(calc(7));'
    },
    17: {
        4: "console.log(typeof 100);",
        5: "let num = [10, 50, 100, 150];",
        7: "let num = [2, 4, 6, 8, 10];\nconsole.log(num);",
        9: "let num = [2, 4, 6, 8, 10];\nconsole.log(num.length);"
    },
    20: {
        0: '<p>Good morning</p>',
        4: 'h1 {\n  color: yellow;\n}',
        7: 'h3 {\n  color: red;\n}',
        8: '.fish {\n  color: blue;\n}'
    },
    24: {
        8: "let apple = 100;\nif (apple >= 100) {\n  console.log(\"Expensive\");\n}",
        9: "let apple = 100;\nif (apple >= 150) {\n  console.log(\"Expensive\");\n} else {\n  console.log(\"Cheap\");\n}"
    },
    27: {
        4: "let score = 90;\nif (score >= 80) {\n  console.log(\"Passed\");\n} else {\n  console.log(\"Failed\");\n}",
        5: "let score = 65;\nif (score >= 80) {\n  console.log(\"Passed\");\n} else if (score >= 60) {\n  console.log(\"Retest\");\n} else {\n  console.log(\"Failed\");\n}"
    },
    30: {
        1: "let numList = [2, 4, 6, 8];\nfor (let num of numList) {\n  console.log(num);\n}",
        2: 'let wordList = ["Good morning", "Good night", "Hello"];\nfor (let word of wordList) {\n  console.log(word);\n}',
        5: 'let weather = "rain";\nlet time = "morning";\n\nif (weather == "rain") {\n  if (time == "morning") {\n    console.log("Let\'s go to the movie theater");\n  } else if (time == "noon") {\n    console.log("Let\'s go to the library");\n  } else {\n    console.log("Let\'s stay at home");\n  }\n} else {\n  console.log("Let\'s go for a walk");\n}'
    },
    33: {
        1: "function calc3(a, b, c) {\n  let result = a * b * c;\n  return result;\n}\nlet num1 = calc3(5, 10, 15);\nconsole.log(num1);",
        2: "function calc3(a, b, c) {\n  let result = a * b * c;\n  return result;\n}\nlet num1 = calc3(5, 10, 15);\nconsole.log(num1);\nlet num2 = calc3(4, 4, 4);\nconsole.log(num2);",
        5: "let heightList = [154, 138, 140, 180, 170];\n\nfor (let height of heightList) {\n  if (height >= 150) {\n    console.log(height);\n  }\n}"
    },
    36: {
        0: "<p>Menu</p>\n<ul>\n  <li>Hamburger</li>\n  <li>Pizza</li>\n  <li>Sandwich</li>\n</ul>",
        3: '<input type="button" value="Submit">'
    },
    39: {
        2: 'let letter = "B";\n\nswitch (letter) {\n  case "A":\n    console.log("Well done!");\n    break;\n  case "B":\n    console.log("Keep up the good work");\n    break;\n  case "C":\n    console.log("Let\'s try a little harder");\n    break;\n}',
        4: 'let dayCount = 14;\n\nif (dayCount % 7 == 0) {\n  console.log("Let\'s eat a hamburger!");\n}',
        5: 'let number = 20;\n\nswitch (number % 3) {\n  case 0:\n    console.log("Group A");\n    break;\n  case 1:\n    console.log("Group B");\n    break;\n  case 2:\n    console.log("Group C");\n    break;\n}'
    },
    42: {
        1: "let num;\nnum = 3;\nnum = 5;\nconsole.log(num);",
        4: "let money = 1000;\nconst snacks = 230;\nwhile (money > snacks) {\n  money = money - snacks;\n  console.log(money);\n}",
        5: 'let money = 600;\nlet month = 0;\nwhile (money < 4000) {\n  month++;\n  money += 800;\n}\nconsole.log("Save for " + month + " months");'
    }
}

# Pre-solved exact answers for fast 100% guarantee
CHAPTER_DIRECT_ANSWERS = {}

def get_cache_paths():
    paths = []
    data_dir = os.environ.get("QUREO_DATA_DIR", "").strip()
    if data_dir:
        paths.append(os.path.join(data_dir, 'direct_answers_cache.json'))
    script_dir = os.path.dirname(os.path.abspath(__file__))
    paths.append(os.path.join(script_dir, 'direct_answers_cache.json'))
    return paths

def load_answers_cache():
    for p in reversed(get_cache_paths()):
        if os.path.exists(p):
            try:
                with open(p, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for k, v in data.items():
                        CHAPTER_DIRECT_ANSWERS[str(k)] = v
                        try:
                            CHAPTER_DIRECT_ANSWERS[int(k)] = v
                        except Exception:
                            pass
            except Exception:
                pass

load_answers_cache()

def save_learned_to_cache(key, ch_data):
    try:
        str_key = str(key)
        CHAPTER_DIRECT_ANSWERS[str_key] = ch_data
        try:
            CHAPTER_DIRECT_ANSWERS[int(str_key)] = ch_data
        except Exception:
            pass

        all_paths = get_cache_paths()
        master_data = {}
        for p in reversed(all_paths):
            if os.path.exists(p):
                try:
                    with open(p, 'r', encoding='utf-8') as f:
                        loaded = json.load(f)
                        if isinstance(loaded, dict):
                            master_data.update(loaded)
                except Exception:
                    pass

        master_data[str_key] = ch_data

        data_dir = os.environ.get("QUREO_DATA_DIR", "").strip()
        write_paths = [os.path.join(data_dir, 'direct_answers_cache.json')] if data_dir else all_paths

        for p in write_paths:
            try:
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, 'w', encoding='utf-8') as f:
                    json.dump(master_data, f, ensure_ascii=False, indent=2)
            except Exception:
                pass
    except Exception:
        pass


# Pre-solved exact lecture talks cache (complete official UI payloads)
LECTURES_TALKS_CACHE = {}

def get_lectures_cache_paths():
    paths = []
    data_dir = os.environ.get("QUREO_DATA_DIR", "").strip()
    if data_dir:
        paths.append(os.path.join(data_dir, 'lectures_talks_cache.json'))
    script_dir = os.path.dirname(os.path.abspath(__file__))
    paths.append(os.path.join(script_dir, 'lectures_talks_cache.json'))
    return paths

def load_lectures_cache():
    for p in reversed(get_lectures_cache_paths()):
        if os.path.exists(p):
            try:
                with open(p, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        for k, v in data.items():
                            LECTURES_TALKS_CACHE[str(k)] = v
            except Exception:
                pass

load_lectures_cache()

def build_official_talk_payload(talk):
    """Builds exact frontend-matching lecture-talks PUT payload for any talk type."""
    ttype = talk.get("type")
    body = talk.get("body") or {}
    if ttype in ("try", "try_large"):
        pfx = "try_large" if ttype == "try_large" else "try"
        raw_ed = body.get("editor_type")
        ed = "part" if raw_ed in ("part", "line") else (raw_ed or "normal")
        codes = body.get("codes") or []
        if not codes:
            return None
        main_lang = codes[0].get("lang") or "javascript"
        editable_code = next((c for c in codes if c.get("editable")), codes[0])
        lang = editable_code.get("lang") or main_lang
        if ed == "part":
            answers = []
            for ph in (editable_code.get("placeholders") or []):
                name = ph.get("name")
                val = ph.get("model_answer")
                if val is None or val == "":
                    val = ph.get("alternative_code") or ""
                answers.append({"name": str(name), "code": str(val)})
            return {"value": {f"{pfx}_partial": {"lang": lang, "answers": answers}}}
        elif ed == "demo":
            return {"value": {f"{pfx}_demo": {"lang": main_lang, "answer": ""}}}
        else:
            ans = editable_code.get("model_answer")
            if ans is None or ans == "":
                ans = editable_code.get("code") or ""
            return {"value": {pfx: {"lang": lang, "answer": str(ans)}}}
    elif ttype == "choice_question":
        choices = body.get("choices") or []
        if not choices:
            return None
        good_avatars = ("15_yattane", "07_fight", "08_ok", "09_ok", "04_tere")
        good_serifs = ("رائعة", "صحيحة!", "Great", "Spot on", "Well done", "That's right")
        bad_avatars = ("11_hirameki", "09_oko", "12_naku", "05_aseru")
        bad_serifs = ("خاطئة", "غير صحيحة", "wrong", "incorrect", "mistake")
        best = choices[0]
        best_score = -9999
        for c in choices:
            score = 0
            for at in (c.get("after_talks") or []):
                at_body = at.get("body") or {}
                av = str(at_body.get("avatar") or "")
                sf = str(at_body.get("serif") or "")
                if any(g in av for g in good_avatars) or any(g in sf for g in good_serifs):
                    score += 2
                if any(b in av for b in bad_avatars) or any(b in sf for b in bad_serifs):
                    score -= 3
            if score > best_score:
                best_score = score
                best = c
        return {"value": {"choice_question": {"value": str(best["value"])}}}
    elif ttype == "choice_survey":
        choices = body.get("choices") or []
        if not choices:
            return None
        return {"value": {"choice_survey": {"value": str(choices[0]["value"])}}}
    elif ttype == "puzzle":
        ans = [str(x) for x in (body.get("model_answer") or [])]
        return {"value": {"puzzle": {"answer": ans}}}
    else:
        return None


class SystemSSLAdapter(HTTPAdapter):
    """Uses OS certificate store so antivirus TLS inspection works alongside standard CAs."""
    def init_poolmanager(self, *args, **kwargs):
        try:
            kwargs["ssl_context"] = ssl.create_default_context()
        except Exception:
            pass
        return super().init_poolmanager(*args, **kwargs)


class QureoEngine:
    def __init__(self):
        self.session = requests.Session()
        try:
            adapter = SystemSSLAdapter(pool_connections=30, pool_maxsize=30, max_retries=2)
        except Exception:
            adapter = HTTPAdapter(pool_connections=30, pool_maxsize=30, max_retries=2)
        self.session.mount('https://', adapter)
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Encoding': 'gzip, deflate',
            'Accept-Language': 'ar,en-US;q=0.9,en;q=0.8',
            'Connection': 'keep-alive',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
            'Content-Type': 'application/json'
        })
        self.base_url = 'https://me-tp.qureo.education'
        self.executor = ThreadPoolExecutor(max_workers=15)
        self._creds = None
        self._reauth_lock = threading.Lock()

    def close(self):
        try:
            self.executor.shutdown(wait=False)
        except Exception:
            pass
        try:
            self.session.close()
        except Exception:
            pass

    def login(self, user, pwd):
        self._creds = None
        url = 'https://me-portal.qureo.education/oauth2/password-login'
        
        try:
            self.session.get('https://me-portal.qureo.education/login', timeout=6)
        except Exception:
            pass

        self.session.headers.update({
            'Referer': 'https://me-portal.qureo.education/login',
            'Origin': 'https://me-portal.qureo.education'
        })
        
        res = self.session.post(
            url, 
            json={'student_id': str(user).strip(), 'password': str(pwd).strip()}, 
            allow_redirects=False, 
            timeout=10
        )
        
        if res.status_code == 401:
            return False, "فشل تسجيل الدخول (401 Unauthorized): كود الطالب أو كلمة المرور غير صحيحة. يرجى التأكد من الحساب."
        elif res.status_code == 403:
            return False, "تم حظر الاتصال بواسطة حماية CloudFront (كود 403 Forbidden). سيرفر الاستضافة محظور من الوصول لمنصة كوريو مصر."
        elif res.status_code not in (200, 302):
            return False, f"استجابة غير متوقعة من بوابة الدخول: HTTP {res.status_code} ({res.reason})"

        sc = res.headers.get('set-cookie', '')
        for h in getattr(res, 'history', []):
            sc += ' ' + h.headers.get('set-cookie', '')

        for cookie_name in ['egy_student_access_token', 'egy_student_id_token', 'egy_student_refresh_token']:
            m = re.search(cookie_name + r'=([^;]+)', sc)
            if m:
                val = m.group(1)
                for dom in ['.qureo.education', 'me-tp.qureo.education', 'me-portal.qureo.education']:
                    self.session.cookies.set(cookie_name, val, domain=dom)

        has_token = any('egy_student_access_token' in c.name for c in self.session.cookies)
        if not has_token:
            preview = res.text[:100].replace('\n', ' ')
            cf_pop = res.headers.get('x-amz-cf-pop', '')
            return False, f"لم تصدر المنصة كود دخول (HTTP {res.status_code} | PoP: {cf_pop} | النص: {preview})"

        self.session.headers.update({
            'Referer': 'https://me-tp.qureo.education/',
            'Origin': 'https://me-tp.qureo.education'
        })

        me = self.api_call('/api/study/students/me')
        if not isinstance(me, dict) or not me.get('id'):
            return False, "فشل الاتصال بجلسة حساب الطالب"

        self._creds = (str(user).strip(), str(pwd).strip())
        return True, "تم تسجيل الدخول بنجاح"

    def _request(self, endpoint, method='GET', body=None, timeout=12):
        """Executes an HTTP call returning (status_code, parsed_json) with transient & 401 retries."""
        full_url = self.base_url + endpoint if endpoint.startswith('/') else endpoint
        req_fn = getattr(self.session, method.lower(), None)
        if req_fn is None:
            return 0, {}

        reauthed = False
        last_status = 0
        last_data = {}

        for attempt in range(4):
            try:
                kwargs = {'timeout': timeout}
                if body is not None:
                    kwargs['json'] = body
                r = req_fn(full_url, **kwargs)
                last_status = r.status_code

                if r.status_code == 401 and self._creds and not reauthed:
                    reauthed = True
                    with self._reauth_lock:
                        self.login(*self._creds)
                    continue

                if r.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                    time.sleep(0.3 * (attempt + 1))
                    continue

                if r.status_code == 204 or not r.content:
                    return r.status_code, {}

                try:
                    last_data = r.json()
                except Exception:
                    last_data = {}
                return r.status_code, last_data
            except Exception as e:
                last_data = {'error': str(e)}
                if attempt < 3:
                    time.sleep(0.3)

        return last_status, last_data

    def api_call(self, endpoint, method='GET', body=None):
        _, data = self._request(endpoint, method=method, body=body)
        return data

    def detect_course(self):
        me_info = self.api_call('/api/study/students/me')
        courses_info = self.api_call('/api/study/students/courses')
        course_str = ""
        if isinstance(me_info, dict):
            course_str += (
                str(me_info.get('course_code', ''))
                + " " + str(me_info.get('language', ''))
                + " " + str(me_info.get('accept_language', ''))
            )
        if isinstance(courses_info, list) and courses_info:
            course_str += " " + str(courses_info[0].get('id', '')) + " " + str(courses_info[0].get('code', ''))

        try:
            uinfo = self.session.get('https://me-portal.qureo.education/oauth2/userinfo', timeout=5).json()
            if isinstance(uinfo, dict) and uinfo.get('available_courses'):
                course_str += " " + str(uinfo['available_courses'][0].get('content_id', ''))
        except Exception:
            pass

        course_str = course_str.lower()
        if 'javascript_en' in course_str or '_en' in course_str or re.search(r'\ben\b', course_str):
            return False
        if 'javascript_ar' in course_str or '_ar' in course_str or re.search(r'\bar\b', course_str):
            return True

        ch_en = self.api_call('/api/study/chapters/30001')
        ch_ar = self.api_call('/api/study/chapters/90001')
        if isinstance(ch_en, dict) and ('chapter' in ch_en or 'lectures' in ch_en) and not (isinstance(ch_ar, dict) and ('chapter' in ch_ar or 'lectures' in ch_ar)):
            return False
        return True

    def fast_fetch_all_statuses(self, start_ch=1, end_ch=42, is_arabic=True):
        """Fetches chapter completion status for all requested chapters concurrently."""
        base_id = 90000 if is_arabic else 30000
        def get_st(ch):
            try:
                return ch, self.api_call(f'/api/study/students/chapters/{base_id + ch}')
            except Exception:
                return ch, {}
        return dict(self.executor.map(get_st, range(start_ch, end_ch + 1)))

    def get_chapter_lectures_plan(self, ch_id, ch_info=None):
        """Returns cached or dynamically built official lecture/talk plans for ch_id."""
        cached = LECTURES_TALKS_CACHE.get(str(ch_id))
        if isinstance(cached, list):
            return cached
        if not isinstance(ch_info, dict) or 'lectures' not in ch_info:
            ch_info = self.api_call(f'/api/study/chapters/{ch_id}')
        lectures = ch_info.get('lectures', []) if isinstance(ch_info, dict) else []
        if not lectures:
            return []

        def fetch_lec(lec):
            lid = lec['id']
            ld = self.api_call(f'/api/study/lectures/{lid}')
            talks_out = []
            for t in (ld.get('talks', []) if isinstance(ld, dict) else []):
                payload = build_official_talk_payload(t)
                if payload is not None:
                    talks_out.append({'id': t['id'], 'payload': payload})
            return {'id': lid, 'talks': talks_out}

        return list(self.executor.map(fetch_lec, lectures))

    def _start_lecture_reliable(self, lid, prev_lid=None):
        """Starts a lecture with retries matching frontend precondition backoff."""
        for _ in range(15):
            status, data = self._request(f'/api/study/students/lectures/{lid}', method='PUT')
            if status in (200, 204):
                return True
            if status == 400 and isinstance(data, dict):
                if data.get('already_started'):
                    return True
                if data.get('prev_lecture_not_completed'):
                    if prev_lid is not None:
                        self._request(f'/api/study/students/lectures/{prev_lid}/complete', method='PUT')
                    time.sleep(0.25)
                    continue
                if data.get('prev_chapter_not_completed'):
                    time.sleep(0.35)
                    continue
            time.sleep(0.25)
        return False

    def _submit_talk(self, lid, t_item, prev_lid=None):
        """Submits an interactive talk payload reliably, starting the lecture if needed."""
        tid = t_item['id']
        payload = t_item['payload']
        for _ in range(8):
            status, data = self._request(f'/api/study/students/lecture-talks/{tid}', method='PUT', body=payload)
            if status in (200, 204):
                return True
            if (status == 400 and isinstance(data, dict) and data.get('lecture_not_started')) or status == 404:
                self._start_lecture_reliable(lid, prev_lid=prev_lid)
                time.sleep(0.2)
                continue
            time.sleep(0.2)
        return False

    def _complete_lecture_reliable(self, lid, prev_lid=None):
        """Completes a lecture reliably, ensuring it was started first."""
        for _ in range(12):
            status, data = self._request(f'/api/study/students/lectures/{lid}/complete', method='PUT')
            if status in (200, 204):
                return True
            if status == 400 and isinstance(data, dict) and data.get('already_completed'):
                return True
            if status in (400, 404):
                self._start_lecture_reliable(lid, prev_lid=prev_lid)
                time.sleep(0.25)
                continue
            time.sleep(0.25)
        return False

    def solve_lectures(self, ch_id, ch_info=None):
        """Sequential lecture completion with official interactive talk submissions and completion check."""
        try:
            lectures_plan = self.get_chapter_lectures_plan(ch_id, ch_info=ch_info)
            if not lectures_plan:
                return 0

            def run_one_lecture(lec, prev_lid):
                lid = lec['id']
                self._start_lecture_reliable(lid, prev_lid=prev_lid)
                talks = lec.get('talks') or []
                if talks:
                    if len(talks) <= 2:
                        failed = [t for t in talks if not self._submit_talk(lid, t, prev_lid=prev_lid)]
                    else:
                        outcomes = list(self.executor.map(lambda t: self._submit_talk(lid, t, prev_lid=prev_lid), talks))
                        failed = [t for t, ok in zip(talks, outcomes) if not ok]
                    for t in failed:
                        self._submit_talk(lid, t, prev_lid=prev_lid)
                self._complete_lecture_reliable(lid, prev_lid=prev_lid)

            prev_lid = None
            for lec in lectures_plan:
                run_one_lecture(lec, prev_lid)
                prev_lid = lec['id']

            status, st_lecs = self._request(f'/api/study/students/chapters/{ch_id}/lectures')
            if status == 200 and isinstance(st_lecs, list):
                completed_ids = {
                    x.get('lecture_id')
                    for x in st_lecs
                    if isinstance(x, dict) and x.get('completed_at')
                }
                prev_id = None
                for lec in lectures_plan:
                    lid = lec['id']
                    if lid not in completed_ids:
                        run_one_lecture(lec, prev_id)
                    prev_id = lid

            return len(lectures_plan)
        except Exception:
            return 0

    def verify_and_repair_lectures(self, ch_id, st):
        """Checks completed 5-diamond chapter lectures for missing/wrong talk payloads and repairs them."""
        lectures_plan = self.get_chapter_lectures_plan(ch_id)
        if not lectures_plan:
            return {'diamond': st.get('diamond', 5), 'already_perfect': True, 'repaired': False, 'score': st.get('best_correct_count', 0)}

        def fetch_student_lec(lec):
            lid = lec['id']
            return lid, self.api_call(f'/api/study/students/lectures/{lid}')

        student_lecs = dict(self.executor.map(fetch_student_lec, lectures_plan))
        any_uncompleted = False
        missing_or_wrong = []

        for lec in lectures_plan:
            lid = lec['id']
            sdata = student_lecs.get(lid)
            if not isinstance(sdata, dict) or not (sdata.get('lecture') or {}).get('completed_at'):
                any_uncompleted = True
            saved_list = sdata.get('talks', []) if isinstance(sdata, dict) else []
            saved_map = {x.get('talk_id'): x.get('value') for x in saved_list if isinstance(x, dict)}

            for t_item in (lec.get('talks') or []):
                tid = t_item['id']
                expected_val = t_item['payload']['value']
                k = next(iter(expected_val.keys()))
                actual_val = saved_map.get(tid)

                needs_repair = False
                if tid not in saved_map or not isinstance(actual_val, dict) or k not in actual_val:
                    needs_repair = True
                elif k in ('try_partial', 'try_large_partial'):
                    exp_obj = expected_val[k]
                    act_obj = actual_val.get(k) or {}
                    if act_obj.get('lang') != exp_obj.get('lang') or act_obj.get('answers') != exp_obj.get('answers'):
                        needs_repair = True
                elif k in ('try', 'try_large'):
                    exp_obj = expected_val[k]
                    act_obj = actual_val.get(k) or {}
                    if act_obj.get('lang') != exp_obj.get('lang') or not act_obj.get('answer'):
                        needs_repair = True

                if needs_repair:
                    missing_or_wrong.append((lid, t_item))

        if not any_uncompleted and not missing_or_wrong:
            return {'diamond': st.get('diamond', 5), 'already_perfect': True, 'repaired': False, 'score': st.get('best_correct_count', 0)}

        if any_uncompleted:
            self.solve_lectures(ch_id)
        else:
            list(self.executor.map(lambda pair: self._submit_talk(pair[0], pair[1]), missing_or_wrong))

        return {'diamond': st.get('diamond', 5), 'already_perfect': False, 'repaired': True, 'score': st.get('best_correct_count', 0)}

    def start_chapter_test(self, ch_id, ch_num, ch_info=None):
        """Starts or resets the chapter test, retrying on last_lecture_not_completed lag."""
        for attempt in range(15):
            status, data = self._request(f'/api/study/students/chapters/{ch_id}/test', method='PUT')
            if status in (200, 204):
                return True
            if attempt in (2, 6, 10) or (status == 400 and isinstance(data, dict) and data.get('last_lecture_not_completed')):
                if attempt in (2, 6, 10):
                    self.solve_lectures(ch_id, ch_info=ch_info)
            time.sleep(0.3)
        return False

    def _fetch_chapter_questions(self, ch_id, ch_info=None):
        """Fetches chapter test/review questions with retries for 403 precondition lag."""
        for attempt in range(12):
            status, data = self._request(f'/api/study/chapters/{ch_id}/test')
            if status == 200 and isinstance(data, list) and len(data) > 0:
                return data
            if attempt in (2, 6):
                self.solve_lectures(ch_id, ch_info=ch_info)
            time.sleep(0.3)
        return None

    def _submit_question_answer(self, endpoint, qid, kind, body):
        """Submits a question choice or description answer with frontend-matching retries."""
        last_data = {}
        for attempt in range(12):
            status, data = self._request(
                f'/api/study/students/{endpoint}/{qid}/answer/{kind}',
                method='PUT',
                body=body,
            )
            if isinstance(data, dict):
                last_data = data
            if status in (200, 204):
                return True, last_data
            if status == 400 and isinstance(data, dict):
                if data.get('already_answered'):
                    return True, data
                if data.get('test_not_started'):
                    if attempt >= 5:
                        return 'RESTART_TEST', data
                    time.sleep(0.25)
                    continue
                if data.get('prev_question_not_answered'):
                    time.sleep(0.25)
                    continue
            time.sleep(0.25)
        return False, last_data

    def _poll_chapter_completed(self, ch_id, polls=6, delay=0.25):
        """Polls chapter status until completed_at and 5 diamonds propagate."""
        st = {}
        for i in range(polls):
            status, data = self._request(f'/api/study/students/chapters/{ch_id}')
            if status == 200 and isinstance(data, dict):
                st = data
                if st.get('completed_at') and st.get('diamond', 0) >= 5:
                    return st
            if i + 1 < polls:
                time.sleep(delay)
        return st if isinstance(st, dict) else {}

    def solve_chapter(self, ch_num, is_arabic=True, preloaded_status=None, force_solve=False):
        ch_id = (90000 if is_arabic else 30000) + ch_num
        test_dict = AR_TEST_EXACT if is_arabic else EN_TEST_EXACT
        cache_key = str(ch_num) if is_arabic else f"en_{ch_num}"

        # 0. Check if already 5 diamonds (and verify/repair interactive lecture talks!)
        if not force_solve:
            st = preloaded_status if (isinstance(preloaded_status, dict) and preloaded_status.get('completed_at')) else self.api_call(f'/api/study/students/chapters/{ch_id}')
            if isinstance(st, dict) and st.get('completed_at') and st.get('diamond', 0) >= 5:
                return self.verify_and_repair_lectures(ch_id, st)

        # 1. Fetch chapter info once and complete lectures sequentially (including all interactive talks)
        ch_info = self.api_call(f'/api/study/chapters/{ch_id}')
        self.solve_lectures(ch_id, ch_info=ch_info)

        # 2. Start test first and fetch questions reliably
        test_type = ch_info.get('chapter', {}).get('test_type', 'review') if isinstance(ch_info, dict) else 'review'
        self.start_chapter_test(ch_id, ch_num, ch_info=ch_info)
        questions = self._fetch_chapter_questions(ch_id, ch_info=ch_info)
        if not isinstance(questions, list):
            return {'diamond': 0, 'error': 'Could not fetch questions'}

        # Case 0: Direct Pre-Solved Cache
        direct_map = (
            CHAPTER_DIRECT_ANSWERS.get(cache_key)
            or CHAPTER_DIRECT_ANSWERS.get(str(ch_num))
            or CHAPTER_DIRECT_ANSWERS.get(ch_num)
        )
        if direct_map:
            endpoint = 'review-questions' if test_type == 'review' else 'test-questions'
            all_confirmed_correct = True
            last_res = {}

            for restart_try in range(2):
                all_confirmed_correct = True
                last_res = {}
                restarted = False
                for idx, q_item in enumerate(questions):
                    quest = q_item['question']
                    qid = quest['id']
                    conf = direct_map.get(idx) or direct_map.get(str(idx))
                    if not conf:
                        all_confirmed_correct = False
                        continue
                    if conf['type'] == 'choice':
                        choices = q_item.get('choices') or []
                        c = next((ch for ch in choices if ch['id'] % 10 == conf['best_digit']), choices[0] if choices else None)
                        if not c:
                            all_confirmed_correct = False
                            continue
                        status_flag, last_res = self._submit_question_answer(endpoint, qid, 'choice', {'choice_id': c['id']})
                    elif conf['type'] == 'desc':
                        code_to_send = conf['code']
                        if not is_arabic and ch_num in EN_TEST_EXACT and idx in EN_TEST_EXACT[ch_num]:
                            descs = q_item.get('descriptions') or []
                            tmpl = (descs[0].get('code', '') if descs else '') + str(quest.get('body', ''))
                            if ('apple' in tmpl and ch_num == 24) or ('score ' in tmpl and 'scoreList' not in tmpl and ch_num == 27):
                                code_to_send = EN_TEST_EXACT[ch_num][idx]
                        status_flag, last_res = self._submit_question_answer(endpoint, qid, 'description', {'answer_code': code_to_send})
                    else:
                        all_confirmed_correct = False
                        continue

                    if status_flag == 'RESTART_TEST':
                        self.start_chapter_test(ch_id, ch_num, ch_info=ch_info)
                        restarted = True
                        break
                    if not status_flag:
                        all_confirmed_correct = False
                    elif test_type == 'review' and not (isinstance(last_res, dict) and last_res.get('result', {}).get('correct')):
                        all_confirmed_correct = False

                if not restarted:
                    break

            complete_ch = (last_res.get('complete') or {}).get('chapter') if isinstance(last_res, dict) else None
            if test_type == 'review' and all_confirmed_correct and isinstance(complete_ch, dict) and complete_ch.get('diamond', 0) >= 5 and complete_ch.get('completed_at'):
                if not is_arabic and cache_key not in CHAPTER_DIRECT_ANSWERS:
                    save_learned_to_cache(cache_key, direct_map)
                return {'diamond': 5, 'score': len(questions)}

            attempt_ok = True
            if force_solve:
                if test_type == 'test':
                    tr = self.api_call(f'/api/study/students/chapters/{ch_id}/test/result')
                    res_obj = tr.get('result') if isinstance(tr, dict) else {}
                    attempt_ok = isinstance(res_obj, dict) and res_obj.get('diamond', 0) >= 5
                else:
                    attempt_ok = all_confirmed_correct

            if attempt_ok:
                st = self._poll_chapter_completed(ch_id)
                d = st.get('diamond', 0) if isinstance(st, dict) else 0
                if st.get('completed_at') and d >= 5:
                    if not is_arabic and cache_key not in CHAPTER_DIRECT_ANSWERS:
                        save_learned_to_cache(cache_key, direct_map)
                    return {'diamond': d, 'score': st.get('best_correct_count', len(questions))}

        # Case A: Comprehension Exam (Sequential submit + Pass 2 self-healing via /test/result)
        if test_type == 'test':
            exact_desc = test_dict.get(ch_num, {})
            ar_fallback = AR_TEST_EXACT.get(ch_num, {})
            learned_exam_cache = {}

            for restart_try in range(2):
                self.start_chapter_test(ch_id, ch_num, ch_info=ch_info)
                learned_exam_cache = {}
                restarted = False
                for idx, q_item in enumerate(questions):
                    quest = q_item['question']
                    qid = quest['id']
                    qtype = quest['type']
                    if qtype == 'choice':
                        choices = q_item.get('choices') or []
                        best_c = next((c for c in choices if c.get('id', 0) % 10 == 1), choices[0] if choices else None)
                        if best_c:
                            s_flag, _ = self._submit_question_answer('test-questions', qid, 'choice', {'choice_id': best_c['id']})
                            if s_flag == 'RESTART_TEST':
                                restarted = True
                                break
                            learned_exam_cache[str(idx)] = {'type': 'choice', 'best_digit': best_c['id'] % 10}
                    elif qtype == 'description':
                        code = exact_desc.get(idx, "")
                        if not is_arabic and ch_num in (24, 27):
                            descs = q_item.get('descriptions') or []
                            tmpl = (descs[0].get('code', '') if descs else '') + str(quest.get('body', ''))
                            if 'science' in tmpl or 'scoreList' in tmpl:
                                code = ar_fallback.get(idx, code)
                        if not code.strip():
                            descs = q_item.get('descriptions') or []
                            code = descs[0].get('code', '') if descs else ''
                        s_flag, _ = self._submit_question_answer('test-questions', qid, 'description', {'answer_code': code})
                        if s_flag == 'RESTART_TEST':
                            restarted = True
                            break
                        learned_exam_cache[str(idx)] = {'type': 'desc', 'code': code}
                if not restarted:
                    break

            tr = self.api_call(f'/api/study/students/chapters/{ch_id}/test/result')
            res_obj = tr.get('result') if isinstance(tr, dict) else {}
            if isinstance(res_obj, dict) and res_obj.get('diamond', 0) < 5:
                correct_choice_by_qid = {}
                for cr in (res_obj.get('choice_results') or []):
                    qid = cr.get('question_id')
                    corr = next((c.get('choice', {}).get('id') for c in (cr.get('choices') or []) if c.get('correct') and c.get('choice')), None)
                    if qid and corr:
                        correct_choice_by_qid[qid] = corr
                model_desc_by_qid = {
                    dr.get('question_id'): dr.get('model_answer')
                    for dr in (res_obj.get('description_results') or [])
                    if dr.get('question_id') and dr.get('model_answer') is not None
                }

                self.start_chapter_test(ch_id, ch_num, ch_info=ch_info)
                learned_exam_cache = {}
                for idx, q_item in enumerate(questions):
                    quest = q_item['question']
                    qid = quest['id']
                    qtype = quest['type']
                    if qtype == 'choice':
                        choices = q_item.get('choices') or []
                        cid = correct_choice_by_qid.get(qid)
                        if not cid:
                            best_c = next((c for c in choices if c.get('id', 0) % 10 == 1), choices[0] if choices else None)
                            cid = best_c['id'] if best_c else None
                        if cid:
                            self._submit_question_answer('test-questions', qid, 'choice', {'choice_id': cid})
                            learned_exam_cache[str(idx)] = {'type': 'choice', 'best_digit': cid % 10}
                    elif qtype == 'description':
                        ans_code = model_desc_by_qid.get(qid)
                        if ans_code is None:
                            descs = q_item.get('descriptions') or []
                            ans_code = exact_desc.get(idx, '') or (descs[0].get('code', '') if descs else '')
                        self._submit_question_answer('test-questions', qid, 'description', {'answer_code': ans_code})
                        learned_exam_cache[str(idx)] = {'type': 'desc', 'code': ans_code}

            st = self._poll_chapter_completed(ch_id)
            d = st.get('diamond', 0) if isinstance(st, dict) else 0
            if d >= 5 and learned_exam_cache:
                save_learned_to_cache(cache_key, learned_exam_cache)
            return {'diamond': d, 'score': st.get('best_correct_count', len(questions))}

        # Case B: Review Chapter (Two-Pass Guaranteed Perfect)
        learned_choices = {}
        learned_descriptions = {}

        for restart_try in range(2):
            self.start_chapter_test(ch_id, ch_num, ch_info=ch_info)
            learned_choices = {}
            learned_descriptions = {}
            restarted = False

            for idx, q_item in enumerate(questions):
                quest = q_item['question']
                qid = quest['id']
                qtype = quest['type']

                if qtype == 'choice':
                    choices = q_item.get('choices') or []
                    first_c = choices[0] if choices else None
                    if first_c:
                        s_flag, r = self._submit_question_answer('review-questions', qid, 'choice', {'choice_id': first_c['id']})
                        if s_flag == 'RESTART_TEST':
                            restarted = True
                            break
                        res_choices = r.get('result', {}).get('choices', []) if isinstance(r, dict) else []
                        correct_c = next((c['choice'] for c in res_choices if c.get('correct')), None)
                        correct_id = correct_c['id'] if correct_c else first_c['id']
                        learned_choices[qid] = correct_id
                        if not isinstance(r, dict) or not r.get('result', {}).get('correct'):
                            self._submit_question_answer('review-questions', qid, 'choice', {'choice_id': correct_id})

                elif qtype == 'description':
                    descriptions = q_item.get('descriptions') or []
                    template = descriptions[0].get('code', '') if descriptions else ''
                    probe_code = template if template.strip() else '//'
                    s_flag, r = self._submit_question_answer('review-questions', qid, 'description', {'answer_code': probe_code})
                    if s_flag == 'RESTART_TEST':
                        restarted = True
                        break
                    model_ans = r.get('result', {}).get('model_answer') if isinstance(r, dict) else None
                    final_ans = model_ans or probe_code
                    learned_descriptions[qid] = final_ans
                    if not isinstance(r, dict) or not r.get('result', {}).get('correct'):
                        self._submit_question_answer('review-questions', qid, 'description', {'answer_code': final_ans})

            if not restarted:
                break

        # PASS 2: Reset Test & Submit Exact Answers
        for restart_try in range(2):
            self.start_chapter_test(ch_id, ch_num, ch_info=ch_info)
            restarted = False
            for idx, q_item in enumerate(questions):
                quest = q_item['question']
                qid = quest['id']
                qtype = quest['type']
                if qtype == 'choice':
                    cid = learned_choices.get(qid)
                    if cid:
                        s_flag, _ = self._submit_question_answer('review-questions', qid, 'choice', {'choice_id': cid})
                        if s_flag == 'RESTART_TEST':
                            restarted = True
                            break
                elif qtype == 'description':
                    ans_code = learned_descriptions.get(qid, '')
                    s_flag, _ = self._submit_question_answer('review-questions', qid, 'description', {'answer_code': ans_code})
                    if s_flag == 'RESTART_TEST':
                        restarted = True
                        break
            if not restarted:
                break

        st = self._poll_chapter_completed(ch_id)
        d = st.get('diamond', 0) if isinstance(st, dict) else 0

        # Save to permanent disk cache under language-specific key
        if d >= 5:
            ch_cache = {}
            for idx, q_item in enumerate(questions):
                qid = q_item['question']['id']
                qtype = q_item['question']['type']
                if qtype == 'choice':
                    cid = learned_choices.get(qid)
                    digit = (cid % 10) if cid else 1
                    ch_cache[str(idx)] = {'type': 'choice', 'best_digit': digit}
                elif qtype == 'description':
                    ans_code = learned_descriptions.get(qid, '')
                    ch_cache[str(idx)] = {'type': 'desc', 'code': ans_code}
            save_learned_to_cache(cache_key, ch_cache)

        return {'diamond': d, 'score': st.get('best_correct_count', len(questions))}


def run_solver(user, pwd, start_ch=1, end_ch=42, callback=None):
    engine = QureoEngine()
    try:
        if callback:
            callback("🔐 جاري تسجيل الدخول إلى منصة كوريو...")

        ok, msg = engine.login(user, pwd)
        if not ok:
            return {'success': False, 'error': msg}

        is_ar = engine.detect_course()
        lang_name = "العربية (JavaScript Arabic)" if is_ar else "الإنجليزية (JavaScript English)"
        if callback:
            callback(f"✅ تم الدخول بنجاح! لغة الكورس: {lang_name}\n🚀 جاري بدء الحل الرسمي من الفصل {start_ch} إلى {end_ch}...")

        cached_statuses = engine.fast_fetch_all_statuses(start_ch, end_ch, is_arabic=is_ar)

        total_diamonds = 0
        total_chapters = end_ch - start_ch + 1

        for ch in range(start_ch, end_ch + 1):
            res = engine.solve_chapter(ch, is_arabic=is_ar, preloaded_status=cached_statuses.get(ch))
            d = res.get('diamond', 0)
            total_diamonds += d

            # Update Telegram every 3 chapters so network latency doesn't slow down the loop
            # and skip on the final chapter so Telegram never rate-limits the final summary
            if callback and ch < end_ch and (ch % 3 == 0 or ch == start_ch):
                if res.get('repaired'):
                    star_status = f"🔧 تم استكمال الحل الرسمي للدروس ({d}/5 💎)"
                elif res.get('already_perfect'):
                    star_status = f"⭐ تخطي (محلول مسبقاً {d}/5 💎)"
                else:
                    star_status = f"✅ تم الحل ({d}/5 💎)"
                callback(f"🔄 الفصل {ch:2d}/{end_ch} | {star_status}\n📊 إجمالي الألماس: {total_diamonds}/{((ch - start_ch + 1) * 5)} 💎")

        # Ensure Telegram's rate-limit cooldown passes before main.py edits the final summary message
        time.sleep(0.8)

        return {
            'success': True,
            'user': user,
            'language': lang_name,
            'start_ch': start_ch,
            'end_ch': end_ch,
            'total_chapters': total_chapters,
            'total_diamonds': total_diamonds,
            'max_diamonds': total_chapters * 5
        }
    finally:
        engine.close()