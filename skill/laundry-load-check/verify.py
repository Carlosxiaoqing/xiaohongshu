"""Test the extracted upload ZIP (actual stdin CLI), never a host account or real garment."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import os
import re
import stat
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
SKU = 'laundry-load-check'
FILES = ['SKILL.md','scripts/check.py','references/schema.md','examples/demo.json','examples/expected.json']
MOTION_MAX = {'normal': frozenset(['normal','mild','very_mild']),
              'mild': frozenset(['mild','very_mild']), 'very_mild': frozenset(['very_mild'])}
COLOR = ['white','light','dark','bright']
FABRIC = ['regular','delicate','heavy','lint']


def item(name='样衣', **fields):
    base = dict(name=name,care='machine',max_c=40,motion='normal',color='white',
                fabric='regular',dye='stable',restriction='none',soiling='normal')
    base.update(fields)
    return base


def program(name='确认档', temp_c=30, motion='mild'):
    return {'name':name,'temp_c':temp_c,'motion':motion}


class Entry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory(prefix='laundry-zip-')
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.root = Path(cls.tmp.name)
        with ZipFile(HERE/(SKU+'.zip')) as z:
            assert z.namelist()==FILES and z.testzip() is None
            assert len(z.infolist())==5 and sum(i.file_size for i in z.infolist()) < 30000
            for f in z.infolist():
                assert stat.S_ISREG(f.external_attr >> 16)
                out=cls.root/f.filename
                out.parent.mkdir(parents=True,exist_ok=True)
                assert z.read(f)==(HERE/f.filename).read_bytes()
                out.write_bytes(z.read(f))
        assert 'name: '+SKU in (cls.root/'SKILL.md').read_text(encoding='utf-8')
        cls.script = str(cls.root/'scripts/check.py')
        cls.calls=0

    def run_bytes(self, raw, code=0, guards=False):
        self.__class__.calls+=1
        args = [sys.executable, '-B', self.script]
        if guards:
            args = [sys.executable, '-B', '-c', """
import json, sys, unicodedata
with open(sys.argv[1],'rb') as f: code=compile(f.read(),sys.argv[1],'exec')
seen=[]
def audit(event, args):
    prefix=('open','socket.','subprocess.','os.system','os.exec','os.spawn','os.mkdir','os.rename','os.remove','os.scandir','os.listdir','webbrowser.')
    if event.startswith(prefix):
        seen.append(event); raise AssertionError(event)
sys.addaudithook(audit)
try: exec(code,{'__name__':'__main__','__file__':sys.argv[1]})
except SystemExit as e:
    assert seen==[]
    raise e
""",self.script]
        proc = subprocess.run(args,cwd=self.root,input=raw,capture_output=True,timeout=4,
                              env={**os.environ,'PYTHONIOENCODING':'cp1252','PYTHONUTF8':'0'})
        self.assertEqual(proc.returncode,code,proc.stderr)
        if code==0:
            self.assertEqual(proc.stderr,b'')
            return json.loads(proc.stdout.decode('utf-8'))
        self.assertEqual(proc.stdout,b'')
        self.assertNotIn(b'Traceback',proc.stderr)
        self.assertTrue(proc.stderr.decode('utf-8').strip())
        return proc.stderr.decode('utf-8')

    def invoke(self,value,code=0,guards=False):
        return self.run_bytes(json.dumps(value,ensure_ascii=False).encode(),code,guards)

    def test_example_and_denied_external_calls(self):
        source=(self.root/'examples/demo.json').read_bytes()
        expected=json.loads((self.root/'examples/expected.json').read_text(encoding='utf-8'))
        actual=self.run_bytes(source,guards=True)
        self.assertEqual(expected,actual)
        white,dark=actual['candidate_batches']
        self.assertEqual(white['items'],['白棉衫','白衬衣'])
        self.assertEqual([white['max_c'],white['max_motion']], [30,'mild'])
        self.assertEqual([x['name'] for x in white['matches']],['轻柔30'])
        self.assertEqual(dark['items'],['深色外衣'])
        self.assertEqual(actual['separate_candidates'][0]['items'],['新红衣'])
        self.assertEqual(len(actual['not_machine']),2)
        self.assertEqual(actual['hold'],[{'name':'旧布袋','reasons':['care_missing']}])

    def test_each_missing_field_for_machine_withholds_even_a_solo_item(self):
        for key in ['max_c','motion','color','fabric','dye','restriction','soiling']:
            for missing in ('omit',None):
                with self.subTest(key=key,missing=missing):
                    row=item(dye='new_or_bleeds')
                    if missing=='omit':
                        del row[key]
                    else:
                        row[key]=None
                    a=self.invoke({'items':[row]})
                    self.assertEqual(a['hold'][0]['reasons'],[key+'_missing'])
                    self.assertEqual(a['candidate_batches'],[])
                    self.assertEqual(a['separate_candidates'],[])

    def test_nonmachine_groups_do_not_grant_professional_care(self):
        modes=['hand_only','professional_only','no_home_wash']
        for i,mode in enumerate(modes):
            result=self.invoke({'items':[{'name':'样衣%d'%i,'care':mode}],'programs':[program()]})
            self.assertEqual(result['not_machine'],[{'name':'样衣%d'%i,'care':mode}])
            self.assertEqual(result['candidate_batches'],[])
            self.assertIn('冲突',self.invoke({'items':[item(care=mode)]},2))

    def test_separate_items_and_review_precedence(self):
        rows=[item('深A',dye='new_or_bleeds',color='dark'),
              item('深B',dye='new_or_bleeds',color='dark',restriction='alone'),
              item('深C',color='dark',restriction='review',dye='new_or_bleeds',soiling='heavy_or_special'),
              item('深D',color='dark',restriction='alone'),
              item('深E',color='dark'),
              item('深F',color='dark',fabric='lint'),
              item('深G',color='dark',care=None)]
        a=self.invoke({'items':rows})
        self.assertEqual([x['items'] for x in a['separate_candidates']],[['深A'],['深B'],['深D']])
        self.assertEqual(a['separate_candidates'][1]['reasons'],['dye_transfer_risk','label_alone'])
        self.assertEqual(a['candidate_batches'][1]['items'],['深F'])
        self.assertEqual(a['hold'][0]['reasons'],['other_label_review','heavy_or_special_soiling'])
        self.assertEqual(a['hold'][1]['reasons'],['care_missing'])

    def test_cycle_and_degree_boundaries(self):
        row=item(motion='very_mild',max_c=30)
        for programs,expected in [(None,'not_provided'),([],'none_within_limits'),
                                  ([program('低但过猛',1,'mild'),program('温度过高',31,'very_mild')],'none_within_limits'),
                                  ([program('刚好',30,'very_mild')],'within_limits')]:
            fixture={'items':[row]}
            if programs is not None:
                fixture['programs']=programs
            self.assertEqual(self.invoke(fixture)['candidate_batches'][0]['program_status'],expected)
        e=self.invoke({'items':[item(max_c=95),item('低温样衣',max_c=1,motion='mild')],
                       'programs':[program(temp_c=1)]})
        self.assertEqual(e['candidate_batches'][0]['max_c'],1)
        self.assertEqual(len(e['candidate_batches'][0]['matches']),1)

    def test_all_group_pairs_and_count_boundaries(self):
        data=[item('衣%d'%n,color=COLOR[n%4],fabric=FABRIC[(n//4)%4]) for n in range(100)]
        programs=[program('档%d'%i,temp_c=i+1) for i in range(20)]
        result=self.invoke({'items':data,'programs':programs})
        self.assertEqual(len(result['candidate_batches']),16)
        self.assertEqual(sum(len(x['items']) for x in result['candidate_batches']),100)
        self.assertTrue(all(len(x['matches'])==20 for x in result['candidate_batches']))
        self.invoke({'items':data+[item('多一件')]},2)
        self.invoke({'items':[item()],'programs':programs+[program('多一挡')]},2)

    def test_invalid_structure_unicode_number_and_duplicate_values(self):
        errors=[None,[],{'items':[]},{'items':{}},{},{'items':[None]},{'items':[{}]},
                {'items':[item(max_c=True)]},{'items':[item(max_c=30.0)]},{'items':[item(max_c=96)]},
                {'items':[item(max_c=0)]},{'items':[item(max_c='86F')]},{'items':[item(color='mix')]},
                {'items':[item(fabric='') ]},{'items':[item(care='guess')]},
                {'items':[item(restriction=False)]},{'items':[item(soiling='heavy')]},
                {'items':[item('坏\n名')]},{'items':[item('私\u202e字')]},
                {'items':[item('坏\ud800名')]},{'items':[item('公司'*21)]},
                {'items':[item(' ')]},{'items':[item('<输入>')]},{'items':[item('Ａ'),item('a')]},
                {'items':[item(),'EXTRA']},{'items':[item(bad='账号示例')]},
                {'items':[item()],'programs':None},{'items':[item()],'programs':[program(),program()]},
                {'items':[item()],'programs':[{'name':'只写名字'}]},
                {'items':[item()],'programs':[program(temp_c=False)]},
                {'items':[item()],'programs':[program(motion='turbo')]}]
        for case in errors:
            with self.subTest(case=repr(case)[:100]):
                self.assertNotIn('账号示例',self.run_bytes(json.dumps(case,ensure_ascii=True).encode(),2))

    def test_byte_limits_and_decline_bad_wire_values(self):
        for blob in [b'',b'\xff\xff',b'{"items": NaN}',b'{"items": Infinity}',
                     b'{"items":[{"name":"A","name":"B"}]}',b'{"items":[],"items":[]}',
                     b'['*1200+b']'*1200,b'{"items":[]} true']:
            self.run_bytes(blob,2,guards=True)
        raw=json.dumps({'items':[item('样衣')]}).encode()
        self.run_bytes(raw.ljust(32768,b' '),guards=True)
        self.run_bytes(raw.ljust(32769,b' '),2,guards=True)
        self.run_bytes(b'\xef\xbb\xbf'+raw,guards=True)

    def test_random_fixtures_against_independent_group_and_program_constraints(self):
        rng=Random(231223)
        program_catalog=[program('档%d'%idx, t, level) for idx,(t,level) in
                         enumerate((t,level) for t in [10,20,30,40,60,95] for level in MOTION_MAX)]
        total=0
        for n in range(180):
            data=[]
            for k in range(rng.randint(1,45)):
                option=rng.randrange(9)
                d=item('衣%d'%k,max_c=rng.choice([20,30,40,60,95]),motion=rng.choice(list(MOTION_MAX)),
                       color=rng.choice(COLOR),fabric=rng.choice(FABRIC))
                if option==1: d={'name':d['name'],'care':'no_home_wash'}
                if option==2: d['restriction']='alone'
                if option==3: d['restriction']='review'
                if option==4: d['soiling']='heavy_or_special'
                if option==5: d['dye']='new_or_bleeds'
                if option==6: d['dye']=None
                data.append(d)
            output=self.invoke({'items':data,'programs':program_catalog})
            found=Counter()
            by_name={r['name']:r for r in data}
            for key in ['candidate_batches','separate_candidates']:
                for b in output[key]:
                    rows=[by_name[name] for name in b['items']]
                    found.update(b['items'])
                    if key=='separate_candidates':
                        self.assertEqual(len(rows),1)
                        self.assertTrue(rows[0]['restriction']=='alone' or rows[0]['dye']=='new_or_bleeds')
                    else:
                        self.assertEqual({(i['color'],i['fabric']) for i in rows},{(b['color'],b['fabric'])})
                        self.assertTrue(all(i['restriction']=='none' and i['dye']=='stable' and i['soiling']=='normal' for i in rows))
                    acceptable=[p['name'] for p in program_catalog
                                if all(p['motion'] in MOTION_MAX[i['motion']] and p['temp_c']<=i['max_c'] for i in rows)]
                    self.assertEqual([p['name'] for p in b['matches']], acceptable)
                    self.assertTrue(all(b['max_c']<=i['max_c'] for i in rows))
                    self.assertIn(b['max_c'],[i['max_c'] for i in rows])
                    shared=set.intersection(*[set(MOTION_MAX[i['motion']]) for i in rows])
                    self.assertEqual(shared,MOTION_MAX[b['max_motion']])
            self.assertEqual({r['name'] for r in output['not_machine']},{i['name'] for i in data if i['care']!='machine'})
            self.assertEqual({r['name'] for r in output['hold']},
                             {i['name'] for i in data if i.get('care')=='machine' and
                              (i['restriction']=='review' or i['dye'] is None or i['soiling']!='normal')})
            for key in ['not_machine','hold']:
                found.update(x['name'] for x in output[key])
            self.assertEqual(found,Counter(i['name'] for i in data))
            total+=len(data)
        print('Independent fixture check: 180 fixtures, %d synthetic garments' % total)

    @classmethod
    def tearDownClass(cls):
        print('Exact extracted ZIP entry: %s CLI runs' % cls.calls)


if __name__=='__main__':
    unittest.main(verbosity=2)
