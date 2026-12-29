# SPDX-License-Identifier: GPL-3.0-only
"""Acceptance and repetition regressions; all answers are synthetic, never provider proof."""
import copy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import bv2 as b
import delivery as d
import handoff3 as h
import preflight
import review_contract as review
import review_policy as policy
import source_pool as pool
import check
from fixture_v4 import valid


class SingleReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name).resolve()
        self.doc=valid(self.root)
        self.spec,self.control=d.get_state(self.doc)

    def codes(self,doc=None):
        return {row['code'] for row in d.evaluate(doc or self.doc)['issues']}

    def unissued(self):
        self.control.update(eval_rounds=[],eval_requests=[],review_execution_confirmed=False)

    def test_default_one_complete_blind_reader_and_one_clean_round_delivers(self):
        report=d.evaluate(self.doc)
        self.assertEqual(report['decision'],'DELIVERABLE')
        self.assertEqual(report['review_requirements'],{'readers_per_round':1,'clean_rounds':1})
        self.assertEqual(len(self.control['eval_rounds']),1)
        self.assertEqual(len(self.control['eval_requests']),1)
        self.assertEqual(len(self.control['eval_rounds'][0]['readers']),1)
        self.unissued()
        packets=d.eval_request(self.doc,1,self.root)
        self.assertEqual(len(packets),1)
        packet=packets[0]
        self.assertEqual(packet['protocol'],'3.4')
        self.assertEqual(packet['review_role'],'COMPLETE_BLIND_REVIEW')
        self.assertTrue(packet['scenario_reader'])
        self.assertTrue(all('expected' not in row for row in packet['spec']['test_cases']))
        self.assertTrue(all('expected' in row for row in self.spec['test_cases']))
        self.assertEqual(len(packet['png_files']),len(self.spec['media']))
        pool.Reader(packet)

    def test_one_reader_must_supply_all_scenarios_visuals_questions_and_plan(self):
        cases=[('expected_results',{},'F3_DISAGREEMENT'),('visual_matches',[],'F4_COVERAGE'),
               ('questions',[],'F2_FUNCTIONAL_COVERAGE'),('covered_requirements',[],'F2_COVERAGE'),
               ('plan_completed',False,'F5_PLAN'),('plan_decisions',[],'F5_PLAN_EVIDENCE'),
               ('findings',['Unresolved business contradiction'],'F2_OPEN_FINDING'),
               ('isolated',False,'F2_INDEPENDENCE'),('saw_other_results',True,'F2_INDEPENDENCE'),
               ('execution_evidence','','F2_EXECUTION'),('status','BLOCKED','F2_INDEPENDENCE')]
        for field,value,code in cases:
            with self.subTest(field=field):
                doc=copy.deepcopy(self.doc)
                row=doc['delivery']['control']['eval_rounds'][0]['readers'][0]
                row[field]=value;row['response_sha256']=review.response_sha(row)
                self.assertIn(code,self.codes(doc))
                self.assertEqual(d.evaluate(doc)['decision'],'BLOCKED')

    def test_current_wrong_scenario_and_claimed_png_inspection_never_pass(self):
        row=self.control['eval_rounds'][0]['readers'][0]
        row['expected_results']['TC-01']={'result':'WRONG'}
        row['visual_matches'][0]['method']='NOT_RUN'
        row['response_sha256']=review.response_sha(row)
        self.assertTrue({'F3_DISAGREEMENT','F4_VISUAL','F5_CLEAN_REVIEW'}<=self.codes())

    def test_other_business_approval_and_scope_gates_remain_blocking(self):
        cases=[('approved_spec_sha256',None,'APPROVAL_CURRENT'),
               ('approved_defaults_sha256',None,'D5_APPROVED_DEFAULTS'),
               ('intake',[{'status':'OPEN'}],'D2_ZERO_OPEN'),
               ('architecture_findings',[{'status':'OPEN'}],'D2_ZERO_OPEN'),
               ('system_conflicts',None,'E5_RECONCILIATION'),
               ('review_execution_confirmed',False,'F2_EXECUTION_CONFIRMATION')]
        for field,value,code in cases:
            with self.subTest(field=field):
                doc=copy.deepcopy(self.doc);doc['delivery']['control'][field]=value
                self.assertIn(code,self.codes(doc))
                self.assertEqual(d.evaluate(doc)['decision'],'BLOCKED')

    def test_clean_snapshot_never_reissues_or_repeats_preflight_by_default(self):
        before=b.canonical(self.doc)
        with patch.object(preflight,'inspect',wraps=preflight.inspect) as inspect:
            with self.assertRaisesRegex(b.Invalid,'REVIEW_ALREADY_CLEAN'):
                d.eval_request(self.doc,2,self.root)
        self.assertEqual(inspect.call_count,0)
        self.assertEqual(b.canonical(self.doc),before)

    def test_waiting_for_human_confirmation_does_not_require_another_reader(self):
        self.control['review_execution_confirmed']=False
        before=b.canonical(self.doc)
        self.assertEqual({x for x in self.codes() if x.startswith('F')},{'F2_EXECUTION_CONFIRMATION'})
        self.assertIn('do not run another round',preflight.status(self.doc,self.root)['next_action'])
        with self.assertRaisesRegex(b.Invalid,'REVIEW_ALREADY_CLEAN'):d.eval_request(self.doc,2,self.root)
        self.assertEqual(b.canonical(self.doc),before)
        d.confirm_reviews(self.doc,'SYNTHETIC_CURRENT_RESULT_ACCEPTANCE')
        self.assertEqual(d.evaluate(self.doc)['decision'],'DELIVERABLE')

    def test_issued_waiting_reader_is_immutable_and_not_duplicated(self):
        self.unissued();d.eval_request(self.doc,1,self.root)
        before=b.canonical(self.doc)
        with patch.object(preflight,'inspect',wraps=preflight.inspect) as inspect:
            with self.assertRaisesRegex(b.Invalid,'REVIEW_ALREADY_ISSUED'):d.eval_request(self.doc,1,self.root)
        self.assertEqual(inspect.call_count,0)
        self.assertEqual(b.canonical(self.doc),before)
        self.assertIn('F2_PENDING_REVIEW',self.codes())

    def test_additional_review_needs_actual_reason_receipt_and_keeps_old_proof(self):
        for authority in ({},{'confirmed':True,'reason':'','receipt':'x'},
                          {'confirmed':False,'reason':'Specific risk','receipt':'x'}):
            with self.assertRaises(b.Invalid):d.eval_request(self.doc,2,self.root,additional_review=authority)
        prior=copy.deepcopy(self.control['eval_rounds'])
        approvals={key:self.control[key] for key in ('approved_spec_sha256','approval_receipt','approved_defaults_sha256','defaults_approval_receipt')}
        packets=d.eval_request(self.doc,2,self.root,additional_review={'confirmed':True,'reason':'Synthetic explicit additional risk review','receipt':'SYNTHETIC_ONLY'})
        self.assertEqual(len(packets),1)
        self.assertEqual(self.control['eval_rounds'],prior)
        self.assertEqual({key:self.control[key] for key in approvals},approvals)
        self.assertFalse(self.control['review_execution_confirmed'])
        self.assertEqual(len(self.control['review_confirmation_history']),1)
        self.assertEqual(len(self.control['additional_review_history']),1)
        self.assertIn('F2_PENDING_REVIEW',self.codes())

    def test_confirmation_is_for_actual_completed_bound_results_only(self):
        self.unissued()
        before=b.canonical(self.doc)
        with self.assertRaises(b.Invalid):d.confirm_reviews(self.doc,'SYNTHETIC_PREMATURE')
        self.assertEqual(b.canonical(self.doc),before)
        d.eval_request(self.doc,1,self.root)
        with self.assertRaises(b.Invalid):d.confirm_reviews(self.doc,'SYNTHETIC_PREMATURE')

    def test_recording_same_review_is_idempotent_without_history_or_budget_reset(self):
        before=b.canonical(self.doc)
        result=d.record_round(self.doc,copy.deepcopy(self.control['eval_rounds'][-1]))
        self.assertEqual(result['status'],'REUSED')
        self.assertEqual(b.canonical(self.doc),before)

    def test_existing_33_complete_reviews_and_confirmation_keep_their_policy(self):
        doc=valid(self.root,protocol='3.3')
        before=b.canonical(doc)
        report=d.evaluate(doc)
        self.assertEqual(report['decision'],'DELIVERABLE')
        self.assertEqual(report['review_requirements'],{'readers_per_round':3,'clean_rounds':2})
        self.assertEqual(b.canonical(doc),before)
        doc['delivery']['control']['eval_rounds'].pop()
        self.assertIn('F5_TWO_CLEAN',self.codes(doc))

    def test_partial_old_review_cannot_be_relabelled_as_one_new_reader(self):
        doc=valid(self.root,protocol='3.3')
        control=doc['delivery']['control']
        for rnd in control['eval_rounds']:rnd['readers']=rnd['readers'][:1]
        self.assertIn('F2_READERS',self.codes(doc))
        control['eval_rounds'][-1]['protocol']='3.4'
        self.assertIn('F2_POLICY_BINDING',self.codes(doc))

    def test_old_supported_issued_completion_does_not_overwrite_existing_history(self):
        doc=valid(self.root,protocol='3.3');control=doc['delivery']['control']
        pending=control['eval_rounds'].pop()
        prefix=copy.deepcopy(control['eval_rounds'])
        requests=copy.deepcopy(control['eval_requests'])
        d.record_round(doc,pending)
        self.assertEqual(control['eval_rounds'][:-1],prefix)
        self.assertEqual(control['eval_requests'],requests)
        self.assertEqual(d.evaluate(doc)['decision'],'DELIVERABLE')

    def test_feedback_and_invalidation_retain_requests_results_and_confirmation(self):
        old=copy.deepcopy(self.control)
        d.feedback(self.doc,'Synthetic regression','validation')
        saved=self.control['review_history'][-1]
        self.assertEqual(saved['rounds'],old['eval_rounds'])
        self.assertEqual(saved['requests'],old['eval_requests'])
        self.assertEqual(saved['confirmation']['review_confirmation_receipt'],old['review_confirmation_receipt'])
        self.assertFalse(self.control['review_execution_confirmed'])
        self.assertEqual(self.control['eval_requests'],[])

    def test_unchanged_scoped_checks_reuse_even_in_final_plan(self):
        initial=h.check_plan(self.doc,assets_root=self.root)
        for name,sha in initial['input_sha256'].items():h.record_check(self.doc,name,sha,'PASS',self.root)
        unchanged=h.check_plan(self.doc,final=True,assets_root=self.root)
        self.assertEqual(unchanged['run'],[])
        self.assertTrue(unchanged['final_integrity_required'])
        self.spec['requirements'][0]['statement']+=' Synthetic functional correction.'
        changed=h.check_plan(self.doc,assets_root=self.root)
        self.assertIn('functional',changed['run'])
        self.assertIn('architecture',changed['reuse'])

    def test_scoped_delivery_checks_do_not_fall_back_to_unrelated_complete_suite(self):
        focused=set(check.selected(['scripts/delivery.py']))
        self.assertIn('test_single_review',focused)
        self.assertIn('test_release',focused)
        self.assertNotIn('test_coordination_limits',focused)
        self.assertNotIn('test_workspace_paths',focused)
        self.assertGreater(len(check.selected([],True)),len(focused))

    def test_evaluation_checks_each_distinct_schema_once_without_repeating_current_schema(self):
        with patch.object(d,'schema_errors',wraps=d.schema_errors) as schemas:
            self.assertEqual(d.evaluate(self.doc)['decision'],'DELIVERABLE')
        self.assertEqual([call.args[0]['schemaVersion'] for call in schemas.call_args_list],['3.0','2.0'])
        self.spec.pop('requirements')
        report=d.evaluate(self.doc)
        self.assertEqual(report['decision'],'BLOCKED')
        self.assertIn('D3_SCHEMA',{row['code'] for row in report['issues']})
        self.assertTrue(all(row['status']=='NOT_RUN' for row in report['layers'][1:]))

    def test_public_readiness_verifies_current_and_historical_counts_strictly(self):
        report=d.neutral_report(d.evaluate(self.doc))
        self.assertTrue(policy.report_clean(report))
        for counts in ({'readers_per_round':0,'clean_rounds':0},
                       {'readers_per_round':True,'clean_rounds':True},
                       {'readers_per_round':1,'clean_rounds':2}):
            bad=copy.deepcopy(report);bad['review_requirements']=counts
            self.assertFalse(policy.report_clean(bad))
        old=d.neutral_report(d.evaluate(valid(self.root,protocol='3.3')))
        old.pop('review_requirements')
        self.assertTrue(policy.report_clean(old))

    def test_one_reader_saved_noexcel_handoff_and_asset_tamper_guards(self):
        result=d.package(self.doc,self.root/'out',self.root,False)
        self.assertEqual(d.verify(result['path'])['status'],'PASS')
        path=self.root/self.spec['media'][0]['path'];path.write_bytes(path.read_bytes()+b'changed')
        with self.assertRaises(b.Invalid):d.package(self.doc,self.root/'tampered',self.root,False)


if __name__=='__main__':unittest.main()
