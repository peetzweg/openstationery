import unittest
from manifest import validate,unique

class ManifestTest(unittest.TestCase):
    def setUp(self):
        self.by={'name':'Sample author','url':'https://example.org/studio'}
        self.design={'styles':['planner','technical'],'sunday':True}
        self.data={'series':'Index','author':self.by,'designs':{'my-calendar':self.design}}
    def test_credit(self):
        validate(self.data)
        self.by.pop('url')
        validate(self.data)
    def test_links(self):
        for url in ['javascript:alert(1)','http://example.org','https://me:pass@invalid','https:example.org','https://bad<url']:
            self.by['url']=url
            with self.assertRaises(ValueError):validate(self.data)
    def test_taxonomy(self):
        for tags in [[],['planner','planner'],['spam']]:
            self.design['styles']=tags
            with self.assertRaises(ValueError):validate(self.data)
    def test_discovery(self):
        for key,invalid in [('languages',[]),('languages',['ko']),('languages',['en','xx']),
                            ('keywords',['Dot','dot']),('related',['my-calendar']),('script',True)]:
            with self.assertRaises(ValueError):
                validate({**self.data,'designs':{'my-calendar':{**self.design,key:invalid}}})
        self.design.update(languages=['en','ko'],keywords=['메모'],related=['longhand'])
        validate(self.data)

    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):unique([('slug',1),('slug',2)])
    def test_slug(self):
        self.data['designs']={'../../oops':self.design}
        with self.assertRaises(ValueError):validate(self.data)
    def test_start_flag(self):
        self.design['sunday']='false'
        with self.assertRaises(ValueError):validate(self.data)

if __name__=='__main__':unittest.main()
