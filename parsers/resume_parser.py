import re
from collections import defaultdict

def parse_resume_text(text):
    # Return map with technical_skills and job_titles and full_text
    out = defaultdict(list)
    t = text
    t_lower = t.lower()
    m = re.search(r'over\s+(\d{1,2})\+?\s+years', t_lower)
    if m:
        out['years_experience'] = int(m.group(1))

    # simple skill extraction from lines under 'Core Competencies' or 'Technical Skills'
    skills = set()
    for line in t.splitlines():
        if any(k in line.lower() for k in ('java','python','selenium','jenkins','sql','rest','cucumber','robot','ranorex','uiPath'.lower())):
            for tok in re.findall(r"\b[A-Za-z#+]{2,}\b", line):
                skills.add(tok.strip())
    out['technical_skills'] = list(skills)

    # job titles heuristic: lines containing 'lead','engineer','manager','analyst','principal','qa'
    titles = set()
    for line in t.splitlines():
        ll = line.strip()
        if any(k in ll.lower() for k in ('lead','engineer','manager','analyst','principal','qa','associate','product')):
            if len(ll) < 120:
                titles.add(ll)
    out['job_titles'] = list(titles)
    out['full_text'] = t
    return out

def parse_resume_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()
    return parse_resume_text(text)
