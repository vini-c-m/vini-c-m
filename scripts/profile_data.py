"""Public-only GitHub data. Python standard library; no browser runtime."""
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
import json
import os
import re
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

LOGIN = 'vini-c-m'
PROFILE_REPO = f'{LOGIN}/{LOGIN}'

def request(url, payload=None, token=None):
    headers = {'User-Agent': 'PurpleGold-Profile/1.0', 'Accept': 'application/vnd.github+json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    if payload is not None:
        headers['Content-Type'] = 'application/json'
    for attempt in range(3):
        try:
            req = Request(url, data=json.dumps(payload).encode() if payload is not None else None, headers=headers)
            with urlopen(req, timeout=30) as response:
                return response.read()
        except HTTPError as exc:
            # Never log response bodies, request headers, or tokens.
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise RuntimeError(f'GitHub HTTP {exc.code}; previous assets preserved') from None
        except (URLError, TimeoutError, OSError):
            if attempt == 2:
                raise RuntimeError('GitHub communication failed; previous assets preserved') from None
        time.sleep(2 ** attempt)
    raise RuntimeError('Unreachable request failure')

def api(path, token=None):
    return json.loads(request('https://api.github.com/' + path, token=token))

def public_repos(token=None):
    result, page = [], 1
    while True:
        rows = api(f'users/{LOGIN}/repos?type=owner&per_page=100&page={page}', token)
        if not isinstance(rows, list):
            raise ValueError('Invalid repository response')
        for r in rows:
            if r['private'] or r['owner']['login'].lower() != LOGIN.lower():
                raise ValueError('Unexpected repository scope')
            if r['full_name'].lower() != PROFILE_REPO.lower():
                result.append({k: r[k] for k in ('name', 'full_name', 'fork', 'stargazers_count')})
        if len(rows) < 100:
            return result
        page += 1

class CalendarParser(HTMLParser):
    """Bootstrap only: GitHub's public calendar HTML, not a third-party API."""
    def __init__(self):
        super().__init__()
        self.cells, self.counts, self.active, self.words = {}, {}, None, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'td' and 'data-date' in a:
            self.cells[a['id']] = a['data-date']
        if tag == 'tool-tip' and a.get('for') in self.cells:
            self.active, self.words = a['for'], []

    def handle_data(self, data):
        if self.active:
            self.words.append(data)

    def handle_endtag(self, tag):
        if tag == 'tool-tip' and self.active:
            value = ''.join(self.words).strip()
            match = re.match(r'(No|[\d,]+) contributions? on ', value)
            if not match:
                raise ValueError('Public calendar format changed; refusing to infer counts')
            day = self.cells[self.active]
            count = 0 if match[1] == 'No' else int(match[1].replace(',', ''))
            if day in self.counts:
                raise ValueError('Duplicate public calendar date')
            self.counts[day] = count
            self.active = None

def calendar_public(start, end):
    days = {}
    for year in range(start.year, end.year + 1):
        url = f'https://github.com/users/{LOGIN}/contributions?from={year}-01-01&to={year}-12-31'
        parser = CalendarParser()
        parser.feed(request(url).decode('utf-8'))
        days.update(parser.counts)
    return [{'date': d.isoformat(), 'count': days[d.isoformat()]} for d in daterange(start, end)]

def calendar_graphql(start, end, token):
    query = '''query($login:String!,$from:DateTime!,$to:DateTime!){
      user(login:$login){contributionsCollection(from:$from,to:$to){
        contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}
      }}
    }'''
    result = json.loads(request('https://api.github.com/graphql', {'query': query, 'variables': {
        'login': LOGIN, 'from': f'{start}T00:00:00Z', 'to': f'{end}T23:59:59Z'}}, token))
    if result.get('errors'):
        raise RuntimeError('GitHub GraphQL rejected the query; previous assets preserved')
    calendar = result['data']['user']['contributionsCollection']['contributionCalendar']
    days = [{'date': d['date'], 'count': d['contributionCount']} for week in calendar['weeks'] for d in week['contributionDays'] if str(start) <= d['date'] <= str(end)]
    if sum(d['count'] for d in days) != calendar['totalContributions']:
        raise ValueError('Calendar total does not match daily contributions')
    return days

def daterange(start, end):
    for i in range((end - start).days + 1):
        yield start + timedelta(days=i)

def search_count(kind, start, end, token=None):
    from urllib.parse import urlencode
    query = f'author:{LOGIN} -repo:{PROFILE_REPO} is:public '
    query += f'committer-date:{start}..{end}' if kind == 'commits' else f'type:pr created:{start}..{end}'
    result = api('search/' + kind + '?' + urlencode({'q': query, 'per_page': 1}), token)
    if result.get('incomplete_results', True):
        raise ValueError('Search is incomplete; refusing partial totals')
    count = result['total_count']
    if type(count) is not int or count < 0:
        raise ValueError('Invalid search total')
    return count

def validate(data):
    start, end = date.fromisoformat(data['start']), date.fromisoformat(data['end'])
    if (end - start).days != 364:
        raise ValueError('Expected exactly 365 complete UTC days')
    expected = [str(d) for d in daterange(start, end)]
    days = data['days']
    if [d['date'] for d in days] != expected:
        raise ValueError('Missing, duplicate, unordered or out-of-period dates')
    if any(type(d['count']) is not int or d['count'] < 0 for d in days):
        raise ValueError('Invalid contribution count')
    for key in ('commits', 'pull_requests', 'public_repositories', 'stars'):
        if type(data[key]) is not int or data[key] < 0:
            raise ValueError('Invalid metric')
    if any(type(v) is not int or v < 0 for v in data['languages'].values()):
        raise ValueError('Invalid language bytes')
    if data['login'] != LOGIN:
        raise ValueError('Unexpected account')
    return data

def collect(public_bootstrap=False, end=None):
    end = end or datetime.now(timezone.utc).date() - timedelta(days=1)
    start = end - timedelta(days=364)
    token = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
    if not public_bootstrap and not token:
        raise RuntimeError('GH_TOKEN or GITHUB_TOKEN is required for the GraphQL calendar. Use --public-bootstrap only for public local review.')
    days = calendar_public(start, end) if public_bootstrap else calendar_graphql(start, end, token)
    repos = public_repos(token)
    langs = {}
    for r in repos:
        if not r['fork']:
            values = api(f'repos/{r["full_name"]}/languages', token)
            for language, size in values.items():
                langs[language] = langs.get(language, 0) + size
    data = {'schema': 1, 'login': LOGIN, 'start': str(start), 'end': str(end), 'as_of': str(datetime.now(timezone.utc).date()),
            'source': 'github-public-html-bootstrap' if public_bootstrap else 'github-graphql',
            'scope': 'GitHub contribution calendar visible to the source; private metadata is never requested. Public search metrics exclude the profile repository.',
            'days': sorted(days, key=lambda d: d['date']),
            'commits': search_count('commits', start, end, token),
            'pull_requests': search_count('issues', start, end, token),
            'public_repositories': len(repos), 'stars': sum(r['stargazers_count'] for r in repos if not r['fork']),
            'languages': dict(sorted(langs.items(), key=lambda kv: (-kv[1], kv[0])))}
    return validate(data)

def weekly(data):
    """Sunday–Saturday bins, clipped to the 365-day window, never padded."""
    groups = []
    for day in data['days']:
        d = date.fromisoformat(day['date'])
        sunday = d - timedelta(days=(d.weekday() + 1) % 7)
        if not groups or groups[-1]['week'] != str(sunday):
            groups.append({'week': str(sunday), 'start': str(d), 'end': str(d), 'count': 0, 'days': 0})
        groups[-1]['end'] = str(d)
        groups[-1]['count'] += day['count']
        groups[-1]['days'] += 1
    return groups

def streaks(days):
    longest = run = 0
    for d in days:
        run = run + 1 if d['count'] > 0 else 0
        longest = max(longest, run)
    return run, longest
