#!/usr/bin/env python3
"""Build the Ethical Hacking with Python course (page, lessons, chapter tests).

Course data lives here; all page markup comes from tools/course_builder.py, the
same builder the Basic Computer course uses. Lesson bodies live in
tools/course/hacking_lessons/<slug>.html and the tests in
tools/course/hacking_quizzes/chapter-N.json. Run:

    python3 tools/build_hacking_course.py
"""

import os

import course_builder as cb

ROOT = cb.ROOT
OUT = os.path.join(ROOT, "courses", "ethical-hacking")
SITE = cb.SITE

CHAPTERS = [
    (1, "Ethical Hacking का परिचय", "White hat hacking क्या है, इसकी ज़रूरत और अपना सुरक्षित lab कैसे बनाएँ।", "hack1.jpg", "लैपटॉप पर काम करता hacker, ऊपर shield और padlock"),
    (2, "Python Basics for Hacking", "Python की बुनियाद — variables, loops, functions और security कामों के लिए scripts।", "hack2.jpg", "कोड और terminal दिखाता लैपटॉप, Python जैसा curve और gears"),
    (3, "Reconnaissance और Information Gathering", "Target के बारे में जानकारी जुटाना — passive से active scanning तक।", "hack3.jpg", "नेटवर्क नक्शे पर magnifying glass, WHOIS और DNS दस्तावेज़"),
    (4, "Exploitation Techniques", "Vulnerability जाँचना, buffer overflow समझना और web app की कमज़ोरियाँ।", "hack4.jpg", "टूटा padlock, चाबी और चेतावनी त्रिकोण"),
    (5, "Password Cracking और Wireless Hacking", "Brute force, dictionary attack, hash और Wi-Fi सुरक्षा की मूल बातें।", "hack5.jpg", "कीबोर्ड पर padlock, hash अंक, dictionary और घड़ी"),
    (6, "Malware Analysis और Reverse Engineering", "Malware के प्रकार, sandbox में जाँच और Python code पढ़ना।", "hack7.jpg", "Glass sandbox में bug, microscope और code brackets"),
    (7, "Network Security और Defense", "Python से IDS, network hardening और incident response।", "hack8.jpg", "Network diagram के ऊपर shield और monitoring graph"),
    (8, "Social Engineering और Python", "Phishing, मानवीय कमज़ोरी और उससे बचाव के तरीके।", "hack9.jpg", "Email envelope को खींचता fish hook और चेतावनी"),
    (9, "Advanced Python Techniques", "Pentest workflow, custom framework और automation।", "hack10.jpg", "Terminal के चारों ओर जुड़े modular blocks और gears"),
    (10, "Ethics, Law और Reporting", "Permission, scope, कानूनी सीमाएँ और professional report लिखना।", "hack11.jpg", "Laptop के पास न्याय की तराज़ू और checkmark वाला document"),
]

LESSONS = [
    ("ethical-hacking-kya-hai", "Ethical Hacking क्या है? White Hat, Black Hat और Grey Hat", 1, "Ethical hacking की परिभाषा, इसके फ़ायदे और white, black, grey hat hackers में फ़र्क़।", 6),
    ("hacking-lab-setup", "अपना Hacking Lab सेट करना — Kali Linux और Virtual Machine", 1, "Safe practice के लिए virtual lab, Kali Linux, Python और alag network बनाने का तरीका।", 7),
    ("python-basics-hacking", "Hacking के लिए Python Basics — Data Types से Functions तक", 2, "Variables, loops, conditions और functions — security scripts में कहाँ काम आते हैं।", 7),
    ("python-scripts-automation", "Python Scripts लिखना और काम Automate करना", 2, "Script चलाने का तरीका, files पढ़ना, requests से data लेना और छोटे tools बनाना।", 6),
    ("reconnaissance-kya-hai", "Reconnaissance क्या है? Passive और Active जानकारी जुटाना", 3, "Hacking lifecycle में recon की जगह, OSINT, WHOIS, DNS और public जानकारी का इस्तेमाल।", 6),
    ("python-recon-tools", "Python से Recon — WHOIS, DNS और Port Scanning", 3, "socket, requests और nmap जैसे tools से जानकारी जुटाने की सुरक्षित practice।", 7),
    ("vulnerability-assessment", "Vulnerability Assessment और Exploit की बुनियाद", 4, "CVE, CVSS, buffer overflow का concept और authorized testing में exploit का इस्तेमाल।", 7),
    ("web-exploits-python", "Web Application की कमज़ोरियाँ — SQL Injection, XSS, CSRF", 4, "तीन आम web flaws कैसे काम करते हैं और Python से उन्हें test करने का तरीका।", 7),
    ("password-cracking-basics", "Password Cracking — Brute Force, Dictionary और Hashing", 5, "Hash क्या है, strong password कैसे बनता है और cracking से बचाव कैसे होता है।", 6),
    ("wifi-hacking-basics", "Wi-Fi Security — WPA2, WPA3 और Wireless Testing", 5, "Wi-Fi सुरक्षा के प्रकार, handshake का मतलब और अपने नेटवर्क की जाँच कैसे करें।", 7),
    ("malware-kya-hai", "Malware क्या है? Virus, Worm, Trojan, Ransomware", 6, "Malware के प्रकार, उनका व्यवहार और ethical hacking में malware analysis की भूमिका।", 6),
    ("malware-analysis-python", "Python से Malware Analysis और Reverse Engineering", 6, "Sandbox में sample जाँचना, strings और imports पढ़ना, obfuscation पहचानना — बिना code चलाए।", 7),
    ("ids-python", "Python से Intrusion Detection System (IDS) बनाना", 7, "Traffic monitor करना, suspicious pattern पकड़ना और alert generate करना।", 7),
    ("network-hardening", "Network Hardening और Incident Response", 7, "Firewall नियम, patch management, logging और incident के बाद forensic data जुटाना।", 7),
    ("social-engineering", "Social Engineering — मानवीय कमज़ोरी को समझना", 8, "Phishing, pretexting, baiting कैसे काम करते हैं और कर्मचारी कैसे बच सकते हैं।", 6),
    ("phishing-simulation", "Phishing Simulation और Countermeasures", 8, "अनुमति वाले awareness अभियान, ईमेल indicators और Python से detection tool।", 6),
    ("pentest-workflow", "Penetration Testing Workflow — शुरू से Report तक", 9, "Scoping, testing, evidence, cleanup और report — पूरा professional workflow।", 7),
    ("custom-hacking-framework", "Python से अपना Hacking Framework बनाना", 9, "Modules, CLI, logging और safe defaults वाला reusable framework का ढाँचा।", 7),
    ("legal-boundaries", "कानूनी सीमाएँ — Permission, Scope और IT Act", 10, "लिखित अनुमति, scope definition, India का IT Act और ग़लत scope के नतीजे।", 7),
    ("reporting-documentation", "Report लिखना, Documentation और Career", 10, "Finding को severity के साथ लिखना, remediation सुझाना और cybersecurity में करियर।", 7),
]

# Two lessons share chapter 5; the wireless lesson gets its own artwork.
LESSON_IMG = {"wifi-hacking-basics": ("hack6.jpg", "Wi-Fi router, लैपटॉप और मोबाइल जुड़े हुए, सिग्नल पर lock")}
CHAPTER_IMG = {num: (img, alt) for num, _, _, img, alt in CHAPTERS}

COURSE = cb.Course(
    slug="ethical-hacking",
    label="Ethical Hacking",
    out_dir=OUT,
    lesson_dir=os.path.join(ROOT, "tools", "course", "hacking_lessons"),
    quiz_dir=os.path.join(ROOT, "tools", "course", "hacking_quizzes"),
    chapters=CHAPTERS,
    images=CHAPTER_IMG,
    og_image="/img/courses/hack1.jpg",
    lesson_img=LESSON_IMG,
)


def write(relative, content):
    cb.write(OUT, relative, content)


def build_course_page():
    jsonld = cb.course_jsonld(
        COURSE,
        LESSONS,
        "Ethical Hacking with Python Course in Hindi",
        "Ethical hacking ki buniyad, Python scripting, reconnaissance, exploitation, password aur wireless testing, malware analysis aur reporting — 20 lessons aur 10 chapter tests.",
    )

    body = f"""<main class="wrap">
<div class="crumbs"><a href="/">Home</a><span>/</span><a href="/courses/">Courses</a><span>/</span>Ethical Hacking</div>
<section class="c-hero">
  <span class="eyebrow">Course 2 · Beginner</span>
  <h1>Ethical Hacking with Python — पूरा मुफ़्त कोर्स (Hindi)</h1>
  <p class="lead">कानूनी और ethical तरीके से security testing सीखें — white hat hacking की बुनियाद, Python scripting, information gathering, web vulnerabilities, password और Wi-Fi सुरक्षा, malware analysis, defense और report लिखना। हर लेसन practical सोच के साथ, और हर चैप्टर के बाद 20 सवालों का टेस्ट।</p>
  <ul class="chips"><li>20 लेसन</li><li>10 चैप्टर</li><li>10 टेस्ट</li><li>~2.5 घंटे</li><li>बिल्कुल मुफ़्त</li></ul>
  <a class="cta" href="/courses/ethical-hacking/{LESSONS[0][0]}.html">पहला लेसन शुरू करें</a>
  {COURSE.figure(1, css="fig")}
</section>

<div class="panel">
  <h2>⚠️ पहले यह पढ़ें — सिर्फ़ अनुमति के साथ</h2>
  <p>यह कोर्स सिर्फ़ <b>अपने सिस्टम, अपने lab या जिन पर लिखित अनुमति हो</b> उन पर testing के लिए है। बिना अनुमति किसी दूसरे के नेटवर्क, वेबसाइट, Wi-Fi या डिवाइस पर scanning या attack करना भारत में IT Act जैसे कानूनों के तहत अपराध है — जुर्माना और जेल दोनों हो सकते हैं। यहाँ हर technique ethical और defensive समझ के लिए समझाई गई है, किसी को नुक़सान पहुँचाने के लिए नहीं।</p>
</div>

<div class="panel">
  <h2>इस कोर्स में क्या सीखेंगे</h2>
  <ul class="grid2">
    <li><b>Ethical hacking की बुनियाद</b>White hat, scope, permission और lab setup।</li>
    <li><b>Python for security</b>Scripts, sockets, requests और automation।</li>
    <li><b>Recon और scanning</b>OSINT, WHOIS, DNS और port जानकारी।</li>
    <li><b>Vulnerabilities</b>SQL injection, XSS, CSRF और exploit की सोच।</li>
    <li><b>Passwords और Wi-Fi</b>Hashing, brute force और WPA2/WPA3 सुरक्षा।</li>
    <li><b>Defense और report</b>IDS, hardening, incident response और legal reporting।</li>
  </ul>
</div>

<div class="panel">
  <h2>Playlist — सारे लेसन क्रम से</h2>
  <p style="color:var(--muted)">जहाँ से पढ़ना हो वहाँ क्लिक करें। हर लेसन के अंत में अगला लेसन और हर चैप्टर के बाद 20 सवालों का टेस्ट मिलेगा।</p>
</div>

{cb.playlist(COURSE, LESSONS)}

{cb.tests_panel(COURSE)}

<div class="panel">
  <h2>कैसे पढ़ें</h2>
  <ul>
    <li><b>एक लेसन रोज़:</b> 20 दिन में पूरा कोर्स; जल्दबाज़ी में practical याद नहीं रहता।</li>
    <li><b>Virtual lab में:</b> Kali Linux को VM में चलाएँ, host machine पर सीधे experiment न करें।</li>
    <li><b>हर चैप्टर का टेस्ट:</b> 16+ सही मतलब चैप्टर समझ आ गया; कम हो तो लेसन दोबारा पढ़ें।</li>
    <li><b>नोट्स:</b> हर script और उसके output को अपनी भाषा में लिखें।</li>
  </ul>
</div>
</main>
{cb.foot()}"""
    page = (
        cb.head(
            "Ethical Hacking with Python Course in Hindi — 20 Free Lessons",
            "Ethical hacking सीखें Python के साथ — 20 लेसन, 10 चैप्टर और 10 टेस्ट में। Recon, web vulnerabilities, password, Wi-Fi, malware analysis और defense, आसान Hinglish में।",
            f"{SITE}/courses/ethical-hacking/",
            COURSE.og_image,
            jsonld,
        )
        + body
    )
    write("index.html", page)


def main():
    missing = COURSE.missing_lessons(LESSONS)
    if missing:
        raise SystemExit("missing lesson fragments: " + ", ".join(missing))
    build_course_page()
    cb.build_lessons(COURSE, LESSONS)
    cb.build_quizzes(COURSE, LESSONS)
    print(f"hacking course built: course page + {len(LESSONS)} lessons + {len(COURSE.chapters)} tests")


if __name__ == "__main__":
    main()
