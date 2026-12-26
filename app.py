"""Local content-based career recommender."""
import json
import math
import re
import webbrowser
from collections import Counter
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Skills are ordered by suggested learning sequence.
ROLES = [
    ("Data Analyst", "Find patterns in business data and explain trends with dashboards.", "Excel|SQL|Statistics|Data visualization|Python", "Build a sales dashboard and explain three changes in revenue."),
    ("Data Scientist", "Predict outcomes using statistical models and experiments.", "Python|SQL|Statistics|Machine learning|Data visualization", "Predict bicycle demand and compare errors against a simple baseline."),
    ("Machine Learning Engineer", "Deploy reliable AI models and automate prediction pipelines.", "Python|Git|Machine learning|APIs|Docker|Cloud", "Serve a text classifier through a containerized API and measure latency."),
    ("Frontend Developer", "Build accessible interactive websites and user interfaces.", "HTML|CSS|JavaScript|Git|React|Accessibility", "Create a keyboard-accessible task board with filters."),
    ("Backend Developer", "Design server applications, databases and web services.", "Python|Git|SQL|APIs|Testing|Docker", "Build a booking API with tests for conflicting reservations."),
    ("UX Designer", "Research user needs and prototype intuitive digital experiences.", "User research|Wireframing|Figma|Prototyping|Accessibility", "Interview three volunteers and redesign a checkout flow."),
    ("Product Manager", "Prioritize customer needs and coordinate business and engineering teams.", "Communication|User research|Roadmapping|Analytics|Agile", "Write a feature brief with customer evidence and success metrics."),
    ("Cloud Engineer", "Automate infrastructure and monitor reliable cloud systems.", "Linux|Networking|Python|Cloud|Docker|Monitoring", "Containerize a local website and track its uptime."),
    ("Security Analyst", "Investigate security alerts and protect networks from threats.", "Networking|Linux|Security fundamentals|Log analysis|Monitoring", "Review sample authentication logs and write an incident timeline."),
    ("QA Engineer", "Improve software quality by finding defects and automating tests.", "Testing|Git|SQL|APIs|Python|Test automation", "Write regression tests for a demo shopping cart."),
    ("Digital Marketer", "Grow audiences through search campaigns and creative content.", "Copywriting|SEO|Social media|Analytics|Excel", "Plan a four-week campaign with a measurement dashboard."),
    ("Business Analyst", "Translate stakeholder needs into process improvements and requirements.", "Communication|Excel|Process mapping|SQL|Data visualization", "Map an order process and quantify a proposed improvement."),
]
SKILLS = sorted({s for _, _, group, _ in ROLES for s in group.split('|')})
ALIASES = {'js':'javascript','react.js':'react','ml':'machine learning','aws':'cloud',
           'azure':'cloud','mysql':'sql','postgresql':'sql','power bi':'data visualization',
           'tableau':'data visualization','rest api':'apis','api':'apis','ms excel':'excel'}

def tokenize(text):
    return Counter(re.findall(r'[a-z0-9]+', text.lower()))

DOCS = [tokenize(' '.join(row[:3])) for row in ROLES]
IDF = {word: 1 + math.log((len(DOCS)+1)/(1+sum(word in d for d in DOCS)))
       for word in set().union(*DOCS)}

def vector(doc):
    weights = {w: (1+math.log(n))*IDF[w] for w,n in doc.items() if w in IDF}
    length = math.sqrt(sum(v*v for v in weights.values())) or 1
    return {w:v/length for w,v in weights.items()}

def recommend(skills, interests):
    known = set(skills) & set(SKILLS)
    query = vector(tokenize(interests))
    if not known and not query:
        return []
    results = []
    for (name, desc, group, project), doc in zip(ROLES, DOCS):
        required = group.split('|')
        have = [s for s in required if s in known]
        missing = [s for s in required if s not in known]
        role = vector(doc)
        similarity = sum(v*role.get(w,0) for w,v in query.items())
        coverage = len(have)/len(required)
        score = (.7*coverage+.3*similarity if query and known else
                 coverage if known else similarity)
        if score:
            results.append(dict(name=name, desc=desc, project=project, have=have,
                                missing=missing, score=round(100*score), raw=score))
    return sorted(results, key=lambda r:-r['raw'])

class Handler(BaseHTTPRequestHandler):
    def reply(self, data, status=200):
        html = isinstance(data, bytes)
        body = data if html else json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type', ('text/html' if html else 'application/json')+'; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == '/':
            return self.reply(Path(__file__).with_name('index.html').read_bytes())
        if self.path == '/skills':
            return self.reply(dict(skills=SKILLS, aliases=ALIASES))
        self.reply({},404)

    def do_POST(self):
        if self.path != '/recommend':
            return self.reply({},404)
        try:
            size = int(self.headers.get('Content-Length',0))
            if not 0 < size <= 32000:
                raise ValueError
            data = json.loads(self.rfile.read(size))
            skills, interests = data['skills'], data['interests']
            if not isinstance(skills,list) or not isinstance(interests,str):
                raise ValueError
            rows = recommend(skills, interests)
        except (KeyError, ValueError, TypeError):
            return self.reply({},400)
        self.reply(rows)

if __name__ == '__main__':
    with ThreadingHTTPServer(('127.0.0.1',0), Handler) as server:
        url = f'http://127.0.0.1:{server.server_port}/'
        print('CareerLens running at', url, '  Press Ctrl+C to stop.', flush=True)
        webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
