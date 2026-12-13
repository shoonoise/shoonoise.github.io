#!/usr/bin/env python3
"""Export AI-readable public content from the site's English HTML source."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin
import argparse
import json
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://shoonoise.github.io/'
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

class Node:
    def __init__(self, tag='', attrs=(), children=None):
        self.tag, self.attrs, self.children = tag, dict(attrs), children or []
    def has(self, name):
        return name in self.attrs.get('class', '').split()
    def all(self, predicate):
        result = []
        for child in self.children:
            if isinstance(child, Node):
                if predicate(child): result.append(child)
                result.extend(child.all(predicate))
        return result
    def one(self, predicate):
        return self.all(predicate)[0]
    def text(self):
        if self.has('tip-content') or self.attrs.get('aria-hidden') == 'true': return ''
        if self.tag == 'br': return ' '
        return ''.join(child.text() if isinstance(child, Node) else child for child in self.children)

class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.root = Node(); self.stack = [self.root]; self.feed(source)
    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs); self.stack[-1].children.append(node)
        if tag not in VOID: self.stack.append(node)
    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                self.stack = self.stack[:i]; break
    def handle_data(self, data):
        self.stack[-1].children.append(data)

def text(node): return re.sub(r'\s+', ' ', node.text()).strip()
def cls(name): return lambda node: node.has(name)
def tag(name): return lambda node: node.tag == name

def export():
    sources = {path: (ROOT / path).read_text() for path in ('index.html', 'cv/index.html')}
    home = Page(sources['index.html']).root
    cv = Page(sources['cv/index.html']).root
    name = text(home.one(tag('h1'))).rstrip('.')
    summary = text(home.one(cls('summary')))
    email = home.one(lambda node: node.attrs.get('href', '').startswith('mailto:')).attrs['href'].removeprefix('mailto:')
    preferences = [(text(row.one(tag('dt'))), text(row.one(tag('dd')))) for row in home.one(cls('work-preferences')).all(tag('div'))]
    profile = [f'# {name}', '', 'Preferred name: Sasha. Alex is also acceptable in English and French. Pronouns: he/his.', '', text(home.one(cls('lead'))), '', summary, '', '## Work preferences', '']
    profile += [f'- **{label}:** {value}' for label, value in preferences]
    profile += ['', 'French proficiency: A2, learning; not yet ready for a French-only work environment. The current job search considers only companies based outside Russia.', '', '## Selected and personal projects', '', 'Employer-project years reflect the CV role periods, rather than verified project-specific start and end dates.', '']
    for project in home.all(cls('project')):
        heading = project.one(tag('h3'))
        links = heading.all(tag('a'))
        title = f'[{text(heading)}]({urljoin(BASE, links[0].attrs["href"])})' if links else text(heading)
        paragraphs = project.all(tag('p'))
        metadata = paragraphs[-1]
        company = metadata.text().strip()
        years = metadata.all(cls('project-year'))
        if years:
            company = re.sub(re.escape(text(years[0])) + r'\s*$', '', company).strip() + ' · ' + text(years[0])
        profile += [f'### {title}', '', text(paragraphs[0]), '', company, '']
    profile += ['## Highlights and speaking', '']
    for item in home.one(cls('highlights')).all(tag('li')):
        links = item.all(tag('a'))
        if links:
            speaker = text(item.one(lambda node: node.attrs.get('data-i18n') == 'talk.speaker'))
            profile += [f'- {speaker} [{text(links[0])}]({urljoin(BASE, links[0].attrs["href"])}). ' + text(item.one(cls('talk-summary')))]
        else: profile += ['- ' + text(item)]
    profile += ['', '## Links', '', f'- [Full CV]({BASE}cv/index.md)', '- [GitHub](https://github.com/shoonoise)', '- [LinkedIn](https://www.linkedin.com/in/alexander-kushnarev)', f'- [Email: {email}](mailto:{email})', '']

    resume = [f'# {name}', '', 'Preferred name: Sasha. Alex is also acceptable in English and French. Pronouns: he/his.', '', text(cv.one(cls('cv-title'))), '', f'Paris, France · [{email}](mailto:{email})', '', '## Summary', '']
    resume += [text(p) for p in cv.one(cls('cv-summary')).all(tag('p'))]
    resume += ['', '## Skills and languages', '']
    skills = cv.one(cls('cv-skills'))
    resume += ['- ' + text(code) for code in skills.all(tag('code'))]
    resume += ['', '- Russian: native.', '- English: professional working language.', '- French: A2, learning; not yet ready for a French-only work environment.', '', '## Experience', '']
    for role in cv.all(cls('cv-role')):
        resume += ['### ' + text(role.one(tag('h3'))), '', text(role.one(cls('cv-date'))), '']
        for paragraph in role.all(lambda n: n.has('cv-location') or n.has('cv-team')): resume += [text(paragraph), '']
        resume += ['- ' + text(item) for item in role.all(tag('li'))]
        stacks = role.all(cls('tech-stack'))
        if stacks: resume += ['', 'Tech stack: ' + ', '.join(text(code) for code in stacks[0].all(tag('code')))]
        resume += ['']
    education = cv.one(lambda n: n.attrs.get('id') == 'education')
    resume += ['## Education', '', text(education.one(tag('h3'))), '', text(education.one(cls('cv-date'))), '', '## Current work preferences', '', f'See the [profile and working preferences]({BASE}index.md). The [original PDF]({BASE}assets/home/cv.pdf) is in English; the website includes subsequent direct profile updates.', '']

    guide = f'''# {name}

> Staff Software Engineer and mentor based in Paris, France. Preferred name: Sasha; Alex is also acceptable in English and French. Python, AI, developer experience, machine learning and infrastructure.

Base URL: {BASE}

Public professional profile, projects, work preferences and CV. The Markdown pages below are the English source versions and require no JavaScript. The website also offers French and Russian translations. English is the working language; French is A2 and still being learned.

## Profile

- [Profile, work preferences and projects](index.md): Work authorization in France, CDI/EOR preferences, work setup, languages, mentoring, employer and personal projects, and the Next Hop recording.
- [Complete CV](cv/index.md): Experience, role dates, skills, languages and education.

## Human-readable pages

- [Homepage]({BASE}): EN/FR/RU profile and projects.
- [CV]({BASE}cv/): Separate CV page with the original English PDF download.
'''
    person = {
        '@context': 'https://schema.org', '@type': 'Person', '@id': BASE + '#person',
        'name': name, 'givenName': 'Aleksandr', 'familyName': 'Kushnarev',
        'alternateName': ['Sasha Kushnarev', 'Alex Kushnarev'], 'pronouns': 'he/his', 'url': BASE,
        'jobTitle': 'Staff Software Engineer', 'email': email,
        'description': summary + ' ' + ' '.join(value for _, value in preferences),
        'homeLocation': {'@type': 'Place', 'name': 'Paris, France'},
        'sameAs': ['https://github.com/shoonoise', 'https://www.linkedin.com/in/alexander-kushnarev'],
        'knowsAbout': ['AI engineering', 'Developer Experience', 'Machine Learning', 'Infrastructure', 'Python', 'Distributed Systems', 'Mentoring'],
        'knowsLanguage': [
            {'@type': 'Language', 'name': 'English', 'alternateName': 'en', 'description': 'Professional working language.'},
            {'@type': 'Language', 'name': 'Russian', 'alternateName': 'ru', 'description': 'Native language.'},
            {'@type': 'Language', 'name': 'French', 'alternateName': 'fr', 'description': 'A2, learning. Not yet ready for a French-only work environment.'},
        ],
    }
    outputs = {'index.md': '\n'.join(profile), 'cv/index.md': '\n'.join(resume), 'llms.txt': guide}
    for path, source in sources.items():
        source = re.sub(r'\s*<script type="application/ld\+json" id="person-data">.*?</script>', '', source, flags=re.S)
        source = re.sub(r'\s*<script type="application/json" id="llm-copy-data">.*?</script>', '', source, flags=re.S)
        source = re.sub(r'\s*<link rel="(?:alternate|describedby)" type="(?:text/markdown|text/plain)"[^>]+>', '', source)
        markdown = '/index.md' if path == 'index.html' else '/cv/index.md'
        additions = f'  <link rel="alternate" type="text/markdown" href="{markdown}">\n  <link rel="describedby" type="text/plain" href="/llms.txt">\n'
        additions += '  <script type="application/ld+json" id="person-data">\n' + json.dumps(person, ensure_ascii=False, indent=2) + '\n  </script>\n'
        copy_source = 'index.md' if path == 'index.html' else 'cv/index.md'
        payload = json.dumps(outputs[copy_source], ensure_ascii=False).replace('<', '\\u003c')
        additions += '  <script type="application/json" id="llm-copy-data">' + payload + '</script>\n'
        outputs[path] = source.replace('</head>', additions + '</head>')
    return outputs

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Fail if generated public files are stale.')
    args = parser.parse_args()
    stale = []
    for name, content in export().items():
        path = ROOT / name
        if args.check:
            if not path.exists() or path.read_text() != content: stale.append(name)
        else: path.write_text(content)
    if stale: raise SystemExit('Regenerate AI-readable files: ' + ', '.join(stale))
    print('AI-readable profile, CV, llms.txt and Person data are current.' if args.check else 'Exported AI-readable profile, CV, llms.txt and Person data.')
