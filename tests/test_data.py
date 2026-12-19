import json, re, unittest, xml.etree.ElementTree as ET
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'docs'
class DataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((D/'data/careers.json').read_text())
        cls.c=cls.data['careers']
    def test_count_unique(self):
        self.assertGreaterEqual(len(self.c),1000)
        self.assertEqual(len(self.c),len({c['id'] for c in self.c}))
        self.assertEqual(len(self.c),len({c['title'].casefold() for c in self.c}))
    def test_schema(self):
        for c in self.c:
            self.assertRegex(c['id'],r'^\d{2}-\d{4}\.\d{2}$')
            self.assertTrue(c['description'] and c['title'])
            self.assertTrue(c['group'] in self.data['groups'])
            self.assertIn(c['zone'],[None,1,2,3,4,5])
            self.assertLessEqual(len(c['skills']),5)
            self.assertLessEqual(len(c['tasks']),4)
            self.assertEqual(c['url'],'https://www.onetonline.org/link/summary/'+c['id'])
    def test_pages(self):
        self.assertEqual(len(list((D/'career').glob('*.html'))),len(self.c))
        for c in self.c:
            p=(D/'career'/f"{c['id']}.html").read_text()
            self.assertIn(c['id'],p)
            self.assertIn('CC BY 4.0',p)
        tree=ET.parse(D/'sitemap.xml')
        self.assertIn(len(tree.getroot()),[0,len(self.c)+4])
    def test_provenance(self):
        self.assertEqual(self.data['license'],'CC BY 4.0')
        self.assertRegex(self.data['source_sha256'],r'^[0-9a-f]{64}$')
        self.assertTrue(self.data['source'].startswith('https://www.onetcenter.org/'))
if __name__=='__main__':unittest.main()
