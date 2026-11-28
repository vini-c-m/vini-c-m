"""Meaningful invariants for the native composition and its data updates."""
import json
import hashlib
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from render_native import wordmark,equalizer,replace_data,START,END,dynamic_assets,individual_icon
from profile_data import weekly

class NativeTests(unittest.TestCase):
    def setUp(self):self.data=json.loads((ROOT/'data/public-snapshot.json').read_text(encoding='utf-8'))
    def test_approved_lettering_attributes_preserved(self):
        original=ET.parse(ROOT/'assets/banner.svg').getroot()
        approved=[n.attrib for n in original.iter() if n.attrib.get('data-lettering')=='true']
        for theme in ('light','dark'):
            generated=ET.fromstring(wordmark(theme))
            actual=[n.attrib for n in generated.iter() if n.attrib.get('data-lettering')=='true']
            self.assertEqual(actual,approved)
    def test_native_chart_zeros_and_linear_geometry(self):
        for theme in ('light','dark'):
            for mobile in (False,True):
                svg=ET.fromstring(equalizer(self.data,theme,mobile))
                groups=[n for n in svg.iter() if 'data-count' in n.attrib]
                self.assertEqual([int(g.attrib['data-count']) for g in groups],[w['count'] for w in weekly(self.data)])
                peak=max(int(g.attrib['data-count']) for g in groups)
                for g in groups:
                    count=int(g.attrib['data-count'])
                    height=float(g.attrib['data-height'])
                    self.assertAlmostEqual(height,96*count/peak,places=5)
                    rects=[r for r in g if r.tag.endswith('rect')]
                    if count==0:self.assertFalse(rects)
                    else:
                        low=min(float(r.attrib['y']) for r in rects)
                        high=max(float(r.attrib['y'])+float(r.attrib['height']) for r in rects)
                        self.assertAlmostEqual(high-low,height,places=3)
    def test_update_touches_only_native_data_block(self):
        original='unchanged introduction\n'+START+'old values'+END+'\nunchanged ending'
        updated=replace_data(original,self.data)
        self.assertTrue(updated.startswith('unchanged introduction\n'+START))
        self.assertTrue(updated.endswith(END+'\nunchanged ending'))
        self.assertIn('| Commits indexados | '+str(self.data['commits']),updated)
        self.assertEqual(replace_data(updated,self.data),updated)
    def test_missing_markers_fail_without_writing(self):
        with self.assertRaises(ValueError):replace_data('untagged README',self.data)
    def test_native_assets_have_no_canvas_background(self):
        for path,body in dynamic_assets(self.data).items():
            svg=ET.fromstring(body)
            self.assertFalse(any(n.tag.endswith('script') for n in svg.iter()))
            self.assertFalse(any(n.tag.endswith('rect') and float(n.attrib.get('x',-1))==0 and float(n.attrib.get('y',-1))==0 and float(n.attrib.get('width',0))==float(svg.attrib['width']) for n in svg.iter()),path)
    def test_vendored_logos_are_pinned_and_geometry_is_preserved(self):
        vendor=ROOT/'design/vendors/devicon'
        manifest=json.loads((vendor/'sources.json').read_text())
        self.assertEqual(manifest['license'],'MIT')
        for name,item in manifest['icons'].items():
            source=(vendor/item['file']).read_bytes()
            self.assertEqual(hashlib.sha256(source).hexdigest(),item['sha256'])
            self.assertIn(manifest['revision'],item['source'])
            original=ET.fromstring(source)
            actual=ET.fromstring(individual_icon(name))
            nested=actual.find('{http://www.w3.org/2000/svg}svg')
            # Recoloring and fitting are permitted; the brand's path geometry
            # and coordinate system must remain the same.
            self.assertEqual(nested.attrib['viewBox'],original.attrib['viewBox'])
            for attr in ('d','points','transform'):
                self.assertEqual([e.attrib.get(attr) for e in original.iter()],[e.attrib.get(attr) for e in nested.iter()])

if __name__=='__main__':unittest.main()
