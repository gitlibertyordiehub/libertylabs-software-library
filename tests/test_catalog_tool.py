import unittest,sys,copy,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from catalog_tool import validate,load,plan,compare

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.data=load(ROOT/'catalog/master.json'); self.profiles=load(ROOT/'profiles/candidate-profiles.json')
    def test_baseline(self): self.assertEqual(len(validate(self.data,self.profiles)),301)
    def test_duplicate_id(self):
        self.data['entries'].append(copy.deepcopy(self.data['entries'][0])); self.assertRaises(ValueError,validate,self.data)
    def test_alias_collision(self):
        self.data['entries'][0]['aliases'].append(self.data['entries'][1]['name']); self.assertRaises(ValueError,validate,self.data)
    def test_duplicate_package(self):
        p=[e for e in self.data['entries'] if 'apt' in e['packages']]; p[1]['packages']['apt']=p[0]['packages']['apt'][:]; self.assertRaises(ValueError,validate,self.data)
    def test_bad_package(self):
        e=next(e for e in self.data['entries'] if 'apt' in e['packages']); e['packages']['apt']=['curl; echo unsafe']; self.assertRaises(ValueError,validate,self.data)
    def test_private_field(self):
        self.data['entries'][0]['host']='example'; self.assertRaises(ValueError,validate,self.data)
    def test_profile_dangling(self):
        self.profiles['profiles']['linux-core']['ids'].append('missing'); self.assertRaises(ValueError,validate,self.data,self.profiles)
    def test_plan(self):
        p=plan(self.data,self.profiles,['linux-core','linux-networking','linux-security']); self.assertGreater(p['duplicate_references_removed'],0); self.assertEqual(len(p['packages']),len(set(p['packages'])))
    def test_mixed_managers(self): self.assertRaises(ValueError,plan,self.data,self.profiles,['linux-core','windows-core'])
    def test_compare(self):
        incoming=copy.deepcopy(self.data); incoming['entries']=incoming['entries'][:1]; self.assertEqual(compare(self.data,incoming)[0]['decision'],'manual-review')
    def test_invalid_url(self):
        self.data['entries'][0]['official_url']='javascript:alert(1)'; self.assertRaises(ValueError,validate,self.data)
    def test_unknown_privacy_defaults(self):
        e=next(e for e in self.data['entries'] if e['id']=='curl'); self.assertEqual(e['privacy']['account'],'unknown')
    def test_privacy_enum(self):
        self.data['entries'][0]['privacy']['account']='probably'; self.assertRaises(ValueError,validate,self.data)
    def test_privacy_evidence_required(self):
        e=next(e for e in self.data['entries'] if e['id']=='inkscape'); e['privacy']['evidence']=[]; self.assertRaises(ValueError,validate,self.data)
    def test_manual_only(self):
        for e in self.data['entries']:
            if e['id'] in ('signcut-draw','plasmacam'): self.assertEqual(e['packages'],{})
    def test_maker_overlap(self):
        p=plan(self.data,self.profiles,['linux-desktop','linux-maker-vector']); self.assertEqual(p['duplicate_references_removed'],2)
    def test_new_entries(self):
        self.assertEqual(len(self.profiles['profiles']),9); self.assertEqual(sum(e['id']=='inkscape' for e in self.data['entries']),1); self.assertEqual(sum(e['id']=='hibp' for e in self.data['entries']),1)
    def test_desktop_batch(self):
        expected={'qalculate','killendar','lightcal','t-clock-redux','desktopclock','flipclock'}
        self.assertEqual({e['id'] for e in self.data['entries'] if 'Windows Desktop Utilities' in e['categories']},expected)
    def test_desktop_manual_only(self):
        for e in self.data['entries']:
            if 'Windows Desktop Utilities' in e['categories']:
                self.assertEqual(e['packages'],{})
                self.assertIn('Windows',e['platforms'])
    def test_desktop_no_profile_changes(self):
        ids={i for p in self.profiles['profiles'].values() for i in p['ids']}
        self.assertFalse(ids & {'qalculate','killendar','lightcal','t-clock-redux','desktopclock','flipclock'})
    def test_clock_identity_review(self):
        for e in self.data['entries']:
            if e['id'] in ('desktopclock','flipclock'):
                self.assertIn('confirm',e['notes'].lower())

    def stage2d_changes(self):
        return load(ROOT/'development/STAGE2D2-CHANGESET.json')
    def stage2d_catalog(self):
        raw=(ROOT/'development/baselines/STAGE2D2-master.json').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'6159f49f31d8ba56057cd6e9c1614be08bd06815fac2a91dad7bce0deda1515e')
        return json.loads(raw)
    def test_stage2d_candidate_ids(self):
        c=self.stage2d_changes(); new=set(c['added_ids']); base=set(c['base_records'])
        self.assertEqual(len(new),25); self.assertEqual(len(base),276); self.assertFalse(new&base)
        self.assertEqual({e['id'] for e in self.data['entries']},new|base)
        self.assertEqual([e['id'] for e in self.data['entries'][:276]],list(c['base_records']))
    def test_stage2d_base_records_unchanged_except_aliases(self):
        c=self.stage2d_changes(); by={e['id']:e for e in self.stage2d_catalog()['entries']}
        for ident,expected in c['base_records'].items():
            record=copy.deepcopy(by[ident]); added=c['alias_updates'].get(ident,{}).get('add',[])
            if added:
                self.assertEqual(record['aliases'][-len(added):],added)
                record['aliases']=record['aliases'][:-len(added)]
            actual=hashlib.sha256(json.dumps(record,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
            self.assertEqual(actual,expected,ident)
    def test_stage2d_profiles_byte_preserved(self):
        self.assertEqual(hashlib.sha256((ROOT/'profiles/candidate-profiles.json').read_bytes()).hexdigest(),self.stage2d_changes()['base_profile_file_sha256'])
    def test_stage2d_manual_only_with_evidence(self):
        c=self.stage2d_changes(); selected=set(c['added_ids'])
        for e in self.data['entries']:
            if e['id'] in selected:
                self.assertEqual(e['packages'],{}); self.assertEqual(e['source_types'],['community-suggestion'])
                self.assertTrue(e['official_url']); self.assertIn(e['official_url'],e['privacy']['evidence'])
                self.assertEqual(e['privacy']['reviewed_on'],c['reviewed_on'])
        self.assertFalse(selected & {i for p in self.profiles['profiles'].values() for i in p['ids']})
    def test_stage2d_candidate_comparison(self):
        selected=set(self.stage2d_changes()['added_ids'])
        existing=copy.deepcopy(self.data); incoming=copy.deepcopy(self.data)
        existing['entries']=[e for e in existing['entries'] if e['id'] not in selected]
        incoming['entries']=[e for e in incoming['entries'] if e['id'] in selected]
        self.assertEqual(len(compare(existing,incoming)),25)
        self.assertTrue(all(x['decision']=='new-candidate' for x in compare(existing,incoming)))
    def test_stage2d_alias_resolution(self):
        c=self.stage2d_changes()
        from catalog_tool import normalize
        for ident,change in c['alias_updates'].items():
            self.assertTrue(change['evidence'])
            for alias in change['add']:
                self.assertEqual([e['id'] for e in self.data['entries'] if normalize(alias) in {normalize(x) for x in [e['name'],*e['aliases']]}],[ident])
        self.assertFalse(any(normalize(x)=='anythingllm' for e in self.data['entries'] for x in e['aliases']))
    def test_stage2d_conservative_metadata(self):
        by={e['id']:e for e in self.data['entries']}
        self.assertEqual(by['fritzing']['privacy']['license'],'open-source')
        self.assertEqual(by['fritzing']['privacy']['pricing'],'paid')
        for i in ['davinci-resolve','revo-uninstaller']:
            self.assertEqual(by[i]['privacy']['pricing'],'freemium')
        self.assertEqual(by['sd-memory-card-formatter']['privacy']['license'],'proprietary')
        for i in self.stage2d_changes()['added_ids']:
            self.assertEqual(by[i]['privacy']['telemetry'],'unknown')
    def test_stage2d_preview_payload(self):
        html=(ROOT/'preview/index.html').read_text(encoding='utf-8')
        self.assertIn('Stage 2D.2 preview',html)
        m=re.search(r'<script type="application/json" id="data">(.*?)</script>',html,re.S)
        self.assertIsNotNone(m)
        self.assertEqual(json.loads(m.group(1)),{'entries':self.stage2d_catalog()['entries'],'profiles':self.profiles['profiles']})

if __name__=='__main__': unittest.main()
