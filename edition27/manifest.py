"""One reviewed JSON manifest per series. Checking metadata never imports a submission."""
import json
from locales import LANGUAGES
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).parent
STYLES = {'graphic','minimal','planner','linear','technical','terminal','typography',
          'generative','illustration','photo','sculptural','notes'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    require(len(pairs)==len(dict(pairs)), 'Duplicate JSON key')
    return dict(pairs)


def label(s):
    return isinstance(s,str) and s.isprintable() and 0<len(s.strip())<=60 and '<' not in s


def validate(data):
    require(set(data)=={'series','author','designs'} and label(data['series']), 'Expected series, author and designs')
    by=data['author']
    require(set(by)<={'name','url'} and label(by.get('name')), 'Supply an author name')
    if 'url' in by:
        link=urlsplit(by['url'])
        require(link.scheme=='https' and link.hostname and not link.username and not link.password
                and len(by['url'])<=240 and not re.search(r'[\s\\<>"]',by['url']), 'Use a public HTTPS author link')
    require(isinstance(data['designs'],dict) and data['designs'], 'List the designs')
    for slug,spec in data['designs'].items():
        require(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug) and len(slug)<=64,'Invalid design slug')
        require({'styles','sunday'}<=set(spec)<={'styles','sunday','languages','keywords','related'} and type(spec['sunday']) is bool,slug+' needs styles and sunday')
        for key,limit in [('languages',len(LANGUAGES)),('keywords',16),('related',6)]:
            values=spec.get(key,[])
            require(isinstance(values,list) and len(values)<=limit and
                    all(label(v) and v==v.strip() for v in values) and
                    len({v.casefold() for v in values})==len(values),slug+' invalid '+key)
        langs=spec.get('languages',['en'])
        require(langs and langs[0]=='en' and set(langs)<=LANGUAGES.keys(),slug+' invalid languages')
        require(slug not in spec.get('related',[]),slug+' links to itself')
        tags=spec['styles']
        require(isinstance(tags,list) and 1<=len(tags)<=4 and len(set(tags))==len(tags) and
                set(tags)<=STYLES,slug+' needs 1–4 unique known styles')


def load():
    groups={}
    ids=set()
    for path in sorted((ROOT/'templates').glob('*.json')):
        data=json.loads(path.read_text(),object_pairs_hook=unique)
        validate(data)
        require(re.fullmatch('[a-z][a-z0-9_]*',path.stem) and (ROOT/'series'/(path.stem+'.py')).is_file(),str(path))
        require(not ids.intersection(data['designs']), 'Duplicate design in '+path.name)
        ids.update(data['designs'])
        groups[path.stem]=data
    series={p.stem for p in (ROOT/'series').glob('*.py') if not p.stem.startswith('_')}
    require(series==set(groups), 'Missing matching series metadata for '+str(series-set(groups)))
    for group in groups.values():
        for slug,spec in group['designs'].items():
            require(set(spec.get('related',[]))<=ids,slug+' unknown related design')
    return groups


GROUPS=load()
if __name__=='__main__':
    print(sum(len(g['designs']) for g in GROUPS.values()),'designs in',len(GROUPS),'series')
