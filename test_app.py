import unittest
import threading
from urllib.request import urlopen
from app import *

class Tests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(recommend([], 'xyzzy'), [])

    def test_interests(self):
        self.assertEqual(recommend([], 'security threats')[0]['name'], 'Security Analyst')

    def test_complete(self):
        for name, _, group, _ in ROLES:
            best = recommend(group.split('|'), '')[0]
            self.assertEqual((best['name'], best['score'], best['missing']), (name,100,[]))

    def test_server(self):
        with ThreadingHTTPServer(('127.0.0.1',0), Handler) as server:
            threading.Thread(target=server.serve_forever,daemon=True).start()
            url = f'http://127.0.0.1:{server.server_port}/'
            try:
                self.assertIn(b'CareerLens',urlopen(url).read())
                self.assertEqual(json.load(urlopen(url+'skills'))['skills'], SKILLS)
                payload = dict(skills=['SQL','Excel','Python','Data visualization'], interests=ROLES[0][1])
                best = json.load(urlopen(url+'recommend',json.dumps(payload).encode()))[0]
                self.assertEqual(best['missing'],['Statistics'])
            finally:
                server.shutdown()
