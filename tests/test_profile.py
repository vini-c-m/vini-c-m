"""Behavior tests for real-data handling, geometry and failure preservation."""
import copy
from datetime import date, timedelta
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from profile_data import CalendarParser, calendar_graphql, collect, daterange, public_repos, request, search_count, streaks, validate, weekly
from render import dynamic_assets, equalizer
from update_profile import publish

def fixture(start='2025-11-28'):
    start=date.fromisoformat(start)
    end=start+timedelta(days=364)
    return {'schema':1,'login':'vini-c-m','start':str(start),'end':str(end),'source':'test',
            'days':[{'date':str(d),'count':0} for d in daterange(start,end)],
            'commits':0,'pull_requests':0,'public_repositories':0,'stars':0,'languages':{}}

class CalendarTests(unittest.TestCase):
    def test_daily_snapshot_is_valid(self):
        data=json.loads((ROOT/'data/public-snapshot.json').read_text(encoding='utf-8'))
        validate(data)
        self.assertEqual(sum(g['count'] for g in weekly(data)),sum(d['count'] for d in data['days']))

    def test_partial_weeks_and_sunday_boundaries(self):
        data=fixture()
        data['days'][0]['count']=2
        data['days'][-1]['count']=3
        groups=weekly(data)
        self.assertEqual(len(groups),53)
        self.assertEqual(groups[0]['days'],2)
        self.assertEqual(groups[-1]['days'],6)
        self.assertEqual(sum(g['days'] for g in groups),365)
        self.assertEqual(sum(g['count'] for g in groups),5)

    def test_all_possible_week_alignments_and_leap_boundary(self):
        for year in (2023,2024,2025,2026):
            for offset in range(7):
                data=fixture(str(date(year,1,1)+timedelta(days=offset)))
                groups=weekly(validate(data))
                self.assertEqual(len(groups),53)
                self.assertEqual(sum(g['days'] for g in groups),365)
                self.assertTrue(all(1<=g['days']<=7 for g in groups))

    def test_no_implicit_day_padding(self):
        data=fixture()
        data['days'].pop()
        with self.assertRaises(ValueError):validate(data)

    def test_duplicate_day_rejected(self):
        data=fixture()
        data['days'][1]=copy.deepcopy(data['days'][0])
        with self.assertRaises(ValueError):validate(data)

    def test_negative_and_fractional_counts_rejected(self):
        for value in (-1,1.5,True):
            data=fixture()
            data['days'][0]['count']=value
            with self.assertRaises(ValueError):validate(data)

    def test_streaks_are_window_limited(self):
        self.assertEqual(streaks([{'count':x} for x in (2,3,0,1,1,1,0)]),(0,3))
        self.assertEqual(streaks([{'count':x} for x in (0,2,1)]),(2,2))
        self.assertEqual(streaks([{'count':0}]*365),(0,0))

    def test_public_bootstrap_parser(self):
        p=CalendarParser()
        p.feed('<td id="d1" data-date="2026-01-01"></td><tool-tip for="d1">No contributions on January 1st.</tool-tip><td id="d2" data-date="2026-01-02"></td><tool-tip for="d2">1,234 contributions on January 2nd.</tool-tip>')
        self.assertEqual(p.counts,{'2026-01-01':0,'2026-01-02':1234})

    def test_changed_html_fails_closed(self):
        p=CalendarParser()
        with self.assertRaises(ValueError):
            p.feed('<td id="a" data-date="2026-01-01"></td><tool-tip for="a">Unknown format</tool-tip>')

class GeometryTests(unittest.TestCase):
    def test_zero_weeks_have_no_fake_segments(self):
        root=ET.fromstring(equalizer(fixture()))
        bars=[g for g in root.iter() if 'data-count' in g.attrib]
        self.assertEqual(len(bars),53)
        self.assertTrue(all(not any(c.tag.endswith('rect') for c in g) for g in bars))

    def test_exact_linear_envelope_and_fractional_tops(self):
        data=fixture()
        data['days'][0]['count']=1
        data['days'][7]['count']=97
        for mobile in (False,True):
            root=ET.fromstring(equalizer(data,mobile))
            bars=[g for g in root.iter() if 'data-count' in g.attrib]
            heights=[float(g.attrib['data-height']) for g in bars if int(g.attrib['data-count'])]
            self.assertAlmostEqual(max(heights)/min(heights),97,places=4)
            for g in bars:
                if int(g.attrib['data-count']):
                    rects=[c for c in g if c.tag.endswith('rect')]
                    ymin=min(float(r.attrib['y']) for r in rects)
                    ymax=max(float(r.attrib['y'])+float(r.attrib['height']) for r in rects)
                    self.assertAlmostEqual(ymax-ymin,float(g.attrib['data-height']),places=3)

    def test_each_week_retains_original_count(self):
        data=json.loads((ROOT/'data/public-snapshot.json').read_text())
        root=ET.fromstring(equalizer(data))
        actual=[int(g.attrib['data-count']) for g in root.iter() if 'data-count' in g.attrib]
        self.assertEqual(actual,[g['count'] for g in weekly(data)])

    def test_offline_render_is_deterministic(self):
        data=fixture()
        self.assertEqual(dynamic_assets(data),dynamic_assets(data))

class FailureTests(unittest.TestCase):
    def test_incomplete_search_never_becomes_metric(self):
        with patch('profile_data.api',return_value={'incomplete_results':True,'total_count':500}):
            with self.assertRaises(ValueError):search_count('commits',date(2025,1,1),date(2025,12,31))

    def test_graphql_errors_are_not_interpreted_as_zero(self):
        with patch('profile_data.request',return_value=b'{"errors":[{"message":"Denied"}]}'):
            with self.assertRaises(RuntimeError):calendar_graphql(date(2025,1,1),date(2025,12,31),'test')

    def test_graphql_rejects_inconsistent_total(self):
        value={'data':{'user':{'contributionsCollection':{'contributionCalendar':{'totalContributions':2,'weeks':[{'contributionDays':[{'date':'2025-01-01','contributionCount':1}]}]}}}}}
        with patch('profile_data.request',return_value=json.dumps(value).encode()):
            with self.assertRaises(ValueError):calendar_graphql(date(2025,1,1),date(2025,12,31),'test')

    def test_api_pagination_and_public_scope(self):
        row={'name':'r','full_name':'vini-c-m/r','fork':False,'stargazers_count':1,'private':False,'owner':{'login':'vini-c-m'}}
        with patch('profile_data.api',side_effect=[[row]*100,[]]) as api_mock:
            self.assertEqual(len(public_repos()),100)
            self.assertIn('page=2',api_mock.call_args_list[1].args[0])
        with patch('profile_data.api',return_value=[{**row,'private':True}]):
            with self.assertRaises(ValueError):public_repos()

    def test_network_failure_does_not_touch_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            original=root/'assets/a.svg'
            original.parent.mkdir()
            original.write_text('last valid version')
            with patch('profile_data.calendar_public',side_effect=RuntimeError('offline')):
                with self.assertRaises(RuntimeError):collect(public_bootstrap=True)
            self.assertEqual(original.read_text(),'last valid version')

    def test_invalid_svg_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'a.svg').write_text('<svg/>')
            with self.assertRaises(ET.ParseError):publish({'a.svg':'<bad'},root)
            self.assertEqual((root/'a.svg').read_text(),'<svg/>')

    def test_noop_preserves_mtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            self.assertEqual(publish({'a.svg':'<svg/>'},root),1)
            before=(root/'a.svg').stat().st_mtime_ns
            self.assertEqual(publish({'a.svg':'<svg/>'},root),0)
            self.assertEqual(before,(root/'a.svg').stat().st_mtime_ns)

    def test_partial_replace_failure_rolls_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'a.svg').write_text('<svg id="old"/>')
            from os import replace
            count=0
            def fail_second(src,dst):
                nonlocal count
                count+=1
                if count==2:raise OSError('simulated disk error')
                replace(src,dst)
            with patch('update_profile.os.replace',side_effect=fail_second):
                with self.assertRaises(OSError):publish({'a.svg':'<svg id="new"/>','b.svg':'<svg/>'},root)
            self.assertEqual((root/'a.svg').read_text(),'<svg id="old"/>')
            self.assertFalse((root/'b.svg').exists())

if __name__=='__main__':unittest.main()
