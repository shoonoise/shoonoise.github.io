#!/usr/bin/env python3
"""Export public Markdown and embed localized clipboard text from the site source."""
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

# Text specific to the Markdown export. Other translations come from the website.
MARKDOWN_COPY = {
    'en': {
        'identity': 'Preferred name: Sasha. Alex is also acceptable in English and French. Pronouns: he/his.',
        'preferences': 'Work preferences',
        'work_notes': 'French proficiency: A2, learning; not yet ready for a French-only work environment. The current job search considers only companies based outside Russia.',
        'project_heading': 'Selected and personal projects',
        'project_dates': 'Employer-project years reflect the CV role periods, rather than verified project-specific start and end dates.',
        'nav.highlights': 'Highlights and speaking',
        'nav.links': 'Links',
        'nav.cv': 'Full CV',
        'links.email': 'Email',
        'paris': 'Paris, France',
        'nav.summary': 'Summary',
        'nav.skills': 'Skills and languages',
        'cv.russian': 'Russian: native.',
        'cv.english': 'English: professional working language.',
        'french_note': 'French: A2, learning; not yet ready for a French-only work environment.',
        'nav.experience': 'Experience',
        'cv.stack': 'Tech stack:',
        'nav.education': 'Education',
        'current_preferences': 'Current work preferences',
        'resume_footer': 'See the [profile and working preferences]({profile}). The [original PDF]({pdf}) is in English; the website includes subsequent direct profile updates.',
    },
    'fr': {
        'identity': 'Prénom préféré : Sasha. Alex me convient aussi en anglais et en français. Pronoms : il/lui.',
        'preferences': 'Préférences professionnelles',
        'work_notes': 'J’apprends le français au niveau A2 et je ne suis pas encore prêt à travailler dans un environnement uniquement francophone. Je recherche actuellement un poste uniquement auprès d’entreprises basées hors de Russie.',
        'project_heading': 'Projets professionnels et personnels',
        'project_dates': 'Les dates indiquées pour les projets professionnels correspondent aux périodes d’emploi figurant sur le CV.',
        'french_note': 'Français : niveau A2, en cours d’apprentissage. Je ne suis pas encore prêt à travailler dans un environnement uniquement francophone.',
        'current_preferences': 'Préférences professionnelles actuelles',
        'resume_footer': 'Voir le [profil et les préférences professionnelles]({profile}). Le [PDF original]({pdf}) est en anglais. Le site inclut les mises à jour ultérieures du profil.',
    },
    'ru': {
        'identity': 'Предпочитаемое имя: Саша. Местоимения: он/его.',
        'preferences': 'Предпочтения по работе',
        'work_notes': 'Учу французский, уровень A2. Пока не готов работать в полностью франкоязычной среде. В данный момент я рассматриваю работу только в компаниях, которые базируются за пределами России.',
        'project_heading': 'Рабочие и личные проекты',
        'project_dates': 'Для рабочих проектов указаны периоды работы из резюме.',
        'paris': 'Париж, Франция',
        'french_note': 'Французский: уровень A2, продолжаю учить. Пока не готов работать в полностью франкоязычной среде.',
        'current_preferences': 'Текущие предпочтения по работе',
        'resume_footer': 'Подробнее — в [профиле и предпочтениях по работе]({profile}). [Оригинал резюме в PDF]({pdf}) на английском. На сайте есть более свежие обновления профиля.',
    },
}


def read_translations():
    source = (ROOT / 'assets/home/translations.mjs').read_text(encoding='utf-8')
    return json.loads(source.removeprefix('export const translations = ').strip().removesuffix(';'))


def localize(page, translations):
    # The browser also replaces the text of each translated element.
    for node in page.all(lambda node: node.attrs.get('data-i18n') in translations):
        node.children = [translations[node.attrs['data-i18n']]]


def work_preferences(home):
    return [
        (text(row.one(tag('dt'))), text(row.one(tag('dd'))))
        for row in home.one(cls('work-preferences')).all(tag('div'))
    ]


def markdown_pages(home, cv, name, email, language, translations):
    copy = MARKDOWN_COPY['en'] if language == 'en' else {**translations, **MARKDOWN_COPY[language]}
    profile_url = BASE + ('index.md' if language == 'en' else f'?lang={language}')
    resume_url = BASE + ('cv/index.md' if language == 'en' else f'cv/?lang={language}')
    profile = [f'# {name}', '', copy['identity'], '', text(home.one(cls('lead'))), '']
    for paragraph in home.one(cls('summary')).all(tag('p')):
        profile += [text(paragraph), '']
    profile += ['## ' + copy['preferences'], '']
    profile += [f'- **{label}:** {value}' for label, value in work_preferences(home)]
    profile += ['', copy['work_notes'], '', '## ' + copy['project_heading'], '', copy['project_dates'], '']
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
    profile += ['## ' + copy['nav.highlights'], '']
    for item in home.one(cls('highlights')).all(tag('li')):
        links = item.all(tag('a'))
        if links:
            speaker = text(item.one(lambda node: node.attrs.get('data-i18n') == 'talk.speaker'))
            profile += [f'- {speaker} [{text(links[0])}]({urljoin(BASE, links[0].attrs["href"])}). ' + text(item.one(cls('talk-summary')))]
        else: profile += ['- ' + text(item)]
    profile += ['', '## ' + copy['nav.links'], '', f'- [{copy["nav.cv"]}]({resume_url})', '- [GitHub](https://github.com/shoonoise)', '- [LinkedIn](https://www.linkedin.com/in/alexander-kushnarev)', f'- [{copy["links.email"]}: {email}](mailto:{email})', '']

    resume = [f'# {name}', '', copy['identity'], '', text(cv.one(cls('cv-title'))), '', f'{copy["paris"]} · [{email}](mailto:{email})', '', '## ' + copy['nav.summary'], '']
    resume += [text(p) for p in cv.one(cls('cv-summary')).all(tag('p'))]
    resume += ['', '## ' + copy['nav.skills'], '']
    skills = cv.one(cls('cv-skills'))
    resume += ['- ' + text(code) for code in skills.all(tag('code'))]
    resume += ['', f'- {copy["cv.russian"]}', f'- {copy["cv.english"]}', f'- {copy["french_note"]}', '', '## ' + copy['nav.experience'], '']
    for role in cv.all(cls('cv-role')):
        resume += ['### ' + text(role.one(tag('h3'))), '', text(role.one(cls('cv-date'))), '']
        for paragraph in role.all(lambda n: n.has('cv-location') or n.has('cv-team')): resume += [text(paragraph), '']
        resume += ['- ' + text(item) for item in role.all(tag('li'))]
        stacks = role.all(cls('tech-stack'))
        if stacks: resume += ['', copy['cv.stack'] + ' ' + ', '.join(text(code) for code in stacks[0].all(tag('code')))]
        resume += ['']
    education = cv.one(lambda n: n.attrs.get('id') == 'education')
    resume += ['## ' + copy['nav.education'], '', text(education.one(tag('h3'))), '', text(education.one(cls('cv-date'))), '', '## ' + copy['current_preferences'], '', copy['resume_footer'].format(profile=profile_url, pdf=BASE + 'assets/home/cv.pdf'), '']

    return {'index.md': '\n'.join(profile), 'cv/index.md': '\n'.join(resume)}


def export():
    sources = {path: (ROOT / path).read_text() for path in ('index.html', 'cv/index.html')}
    home = Page(sources['index.html']).root
    cv = Page(sources['cv/index.html']).root
    name = text(home.one(tag('h1'))).rstrip('.')
    summary = ' '.join(text(paragraph) for paragraph in home.one(cls('summary')).all(tag('p')))
    email = home.one(lambda node: node.attrs.get('href', '').startswith('mailto:')).attrs['href'].removeprefix('mailto:')
    guide = f'''# {name}

> Staff Software Engineer and mentor based in Paris, France. Goes by Sasha. Alex also works in English and French. Experience in platforms, infrastructure, and product development. Currently focused on building AI systems and helping engineering teams adopt AI.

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
        'description': summary + ' ' + ' '.join(value for _, value in work_preferences(home)),
        'homeLocation': {'@type': 'Place', 'name': 'Paris, France'},
        'sameAs': ['https://github.com/shoonoise', 'https://www.linkedin.com/in/alexander-kushnarev'],
        'knowsAbout': ['AI engineering', 'Developer Experience', 'Machine Learning', 'Infrastructure', 'Python', 'Distributed Systems', 'Mentoring'],
        'knowsLanguage': [
            {'@type': 'Language', 'name': 'English', 'alternateName': 'en', 'description': 'Professional working language.'},
            {'@type': 'Language', 'name': 'Russian', 'alternateName': 'ru', 'description': 'Native language.'},
            {'@type': 'Language', 'name': 'French', 'alternateName': 'fr', 'description': 'A2, learning. Not yet ready for a French-only work environment.'},
        ],
    }
    translations = read_translations()
    markdown = {'en': markdown_pages(home, cv, name, email, 'en', translations['en'])}
    for language in ('fr', 'ru'):
        localized_home = Page(sources['index.html']).root
        localized_cv = Page(sources['cv/index.html']).root
        localize(localized_home, translations[language])
        localize(localized_cv, translations[language])
        markdown[language] = markdown_pages(
            localized_home, localized_cv, name, email, language, translations[language],
        )
    outputs = {**markdown['en'], 'llms.txt': guide}
    for path, source in sources.items():
        source = re.sub(r'\s*<script type="application/ld\+json" id="person-data">.*?</script>', '', source, flags=re.S)
        source = re.sub(r'\s*<script type="application/json" id="llm-copy-data">.*?</script>', '', source, flags=re.S)
        source = re.sub(r'\s*<link rel="(?:alternate|describedby)" type="(?:text/markdown|text/plain)"[^>]+>', '', source)
        markdown_path = '/index.md' if path == 'index.html' else '/cv/index.md'
        additions = f'  <link rel="alternate" type="text/markdown" href="{markdown_path}">\n  <link rel="describedby" type="text/plain" href="/llms.txt">\n'
        additions += '  <script type="application/ld+json" id="person-data">\n' + json.dumps(person, ensure_ascii=False, indent=2) + '\n  </script>\n'
        clipboard = {language: pages[markdown_path.lstrip('/')] for language, pages in markdown.items()}
        payload = json.dumps(clipboard, ensure_ascii=False).replace('<', '\\u003c')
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
