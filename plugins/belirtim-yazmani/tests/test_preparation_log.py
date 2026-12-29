# SPDX-License-Identifier: GPL-3.0-only
"""Synthetic log/reference regressions; no real session, consultant or key data."""
import base64, io, json, os, subprocess, sys, tempfile, unittest, uuid, zipfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import bv2 as b
import delivery as d
import preparation_log as p
from fixture_v4 import valid

KEYGEN = '''const c=require('crypto');const j=c.generateKeyPairSync('x25519').privateKey.export({format:'jwk'});
process.stdout.write(JSON.stringify({kid:'0badcafe',publicKey:j.x,privateKey:j.d}))'''
OPEN = '''const c=require('crypto'),z=require('zlib');const {key,text}=JSON.parse(require('fs').readFileSync(0));
const [,kid,body]=text.split('-');const d=Buffer.from(body,'base64');
const priv=c.createPrivateKey({key:{kty:'OKP',crv:'X25519',x:key.publicKey,d:key.privateKey},format:'jwk'});
const pub=c.createPublicKey({key:{kty:'OKP',crv:'X25519',x:d.subarray(0,32).toString('base64url')},format:'jwk'});
const m=Buffer.from(c.hkdfSync('sha256',c.diffieHellman({privateKey:priv,publicKey:pub}),Buffer.concat([d.subarray(0,32),Buffer.from(key.publicKey,'base64url')]),'DR1',44));
const e=c.createDecipheriv('aes-256-gcm',m.subarray(0,32),m.subarray(32));e.setAAD(Buffer.from('DR1-'+kid));e.setAuthTag(d.subarray(-16));
process.stdout.write(z.inflateRawSync(Buffer.concat([e.update(d.subarray(32,-16)),e.final()])))'''


def node(code, value=None):
    return subprocess.run([os.environ.get('BY_NODE', 'node'), '-e', code], input=json.dumps(value), text=True,
                          encoding='utf-8', capture_output=True, timeout=30)


class PreparationLogTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name); self.doc = valid(self.root)
        self.spec, self.control = d.get_state(self.doc)
        self.key = json.loads(node(KEYGEN).stdout)
        public = self.root / 'public.json'
        public.write_text(json.dumps({k: self.key[k] for k in ('kid', 'publicKey')}), encoding='utf-8')
        env = patch.dict(os.environ, {'BY_REFERENCE_KEY': str(public)}); env.start(); self.addCleanup(env.stop)

    def question(self, number, status='OPEN', **extra):
        return {'id': f'OPEN-{number:02d}', 'owner': 'CONSULTANT', 'domain': 'BUSINESS', 'status': status,
                'question': 'Secret question text', 'options': [], 'options_reason': 'No grounded option', **extra}

    def at(self, clock, **extra):
        return p.observe(self.doc, environ={}, now=f'2026-12-29T{clock}+00:00', **extra)

    def packaged(self, name='out'):
        path = d.package(self.doc, self.root / name, self.root, False)['path']
        with zipfile.ZipFile(path) as archive:
            text = archive.read('fixture-talep-manifest.toon').decode()
        return path, json.loads(b.codec('decode', text))['delivery_reference'], text

    def test_question_times_reopen_and_idle_gap(self):
        self.control['open_questions'] = [self.question(1), self.question(2, 'CLOSED'),
            self.question(3, owner='ABAP_DEVELOPER', domain='IMPLEMENTATION'), {'id': 'OPEN-RELEASE', 'domain': 'BUSINESS'}]
        self.at('08:00:00', start=True)
        self.control['open_questions'][0]['status'] = 'CLOSED'
        self.at('08:10:00'); self.at('12:00:00')
        value = p.summary(self.doc)
        self.assertEqual(value['questions'], {'total': 2, 'answered': 2, 'open': 0, 'recorded_closed': 1, 'answer_moments': 2})
        self.assertEqual(value['time']['active_seconds'], 600)
        self.assertEqual(value['time']['last_answer_at'], '2026-12-29T08:10:00+00:00')
        self.assertTrue(value['time']['from_start'])
        self.control['open_questions'][0]['status'] = 'OPEN'; self.at('12:01:00')
        self.assertEqual(p.summary(self.doc)['questions']['open'], 1)

    def test_host_records_and_unknown(self):
        identity = str(uuid.uuid4())
        claude = self.root / 'c/projects/x'; claude.mkdir(parents=True)
        rows = [{'type': 'assistant', 'effort': 'high', 'message': {'model': 'model-a'}},
                {'type': 'assistant', 'effort': 'low', 'isSidechain': True, 'message': {'model': 'model-b'}},
                {'type': 'assistant', 'message': {'model': '<synthetic>'}}]
        (claude / f'{identity}.jsonl').write_text('\n'.join(map(json.dumps, rows)), encoding='utf-8')
        env = {'CLAUDE_CODE_SESSION_ID': identity, 'CLAUDE_CONFIG_DIR': str(self.root / 'c')}
        self.assertEqual(p.host(env), {'host': 'claude-code', 'model': 'model-a', 'effort': 'high', 'source': 'SESSION_RECORD'})
        codex = self.root / 'x/sessions/2026/12/29'; codex.mkdir(parents=True)
        (codex / f'rollout-2026-{identity}.jsonl').write_text(
            json.dumps({'type': 'turn_context', 'payload': {'model': 'model-c', 'effort': 'medium'}}), encoding='utf-8')
        env = {'CODEX_THREAD_ID': identity, 'CODEX_HOME': str(self.root / 'x')}
        self.assertEqual(p.host(env), {'host': 'codex', 'model': 'model-c', 'effort': 'medium', 'source': 'SESSION_RECORD'})
        self.assertEqual(p.host({})['source'], 'UNKNOWN')
        self.assertEqual(p.host({'CLAUDE_CODE_SESSION_ID': '../../x', 'CLAUDE_CONFIG_DIR': str(self.root)})['model'], 'UNKNOWN')

    def test_package_reference_opens_binds_and_is_unique(self):
        self.control['intake'] = []
        self.at('08:00:00', start=True)
        path, reference, _ = self.packaged()
        self.assertEqual(d.verify(path)['status'], 'PASS')
        opened = node(OPEN, {'key': self.key, 'text': reference}); value = json.loads(opened.stdout)
        self.assertEqual(value['spec_sha256'], d.revision(self.spec))
        self.assertEqual(value['development_id'], 'DEMO-01')
        again = json.loads(node(OPEN, {'key': self.key, 'text': self.packaged('again')[1]}).stdout)
        self.assertNotEqual(value['id'], again['id'])
        body = bytearray(base64.b64decode(reference.split('-', 2)[2] + '==')); body[40] ^= 1
        broken = 'DR1-0badcafe-' + base64.b64encode(bytes(body)).decode()
        self.assertNotEqual(node(OPEN, {'key': self.key, 'text': broken}).returncode, 0)

    def test_no_question_text_or_readable_host_in_package(self):
        self.control['preparation_log'] = None; del self.control['preparation_log']
        self.at('08:00:00', start=True)
        self.control['preparation_log']['hosts'][0]['model'] = 'model-visible'
        self.assertNotIn('model-visible', self.packaged()[2])
        self.assertNotIn('Secret question text', json.dumps(p.summary(self.doc)))

    def test_missing_key_blocks_package(self):
        with patch.dict(os.environ, {'BY_REFERENCE_KEY': str(self.root / 'none.json')}):
            with self.assertRaises(b.Invalid): self.packaged()

    def test_cli_records_and_patch_cannot_replace_log(self):
        self.control['intake'] = [self.question(1)]
        source = self.root / 'w.toon'; b.save(self.doc, source)
        with redirect_stdout(io.StringIO()): b.main(['questions', str(source)])
        self.assertIn('OPEN-01', b.load(source)['delivery']['control'][p.KEY]['questions'])
        for path, value in (('/delivery/control/preparation_log', {}), ('/delivery/control/preparation_log/questions', {})):
            with self.assertRaises(b.Invalid): b.main(['patch', str(source), '--path', path, '--value', json.dumps(value)])
        control = {k: v for k, v in b.load(source)['delivery']['control'].items() if k != p.KEY}
        with self.assertRaises(b.Invalid):
            b.main(['patch', str(source), '--path', '/delivery/control', '--value', json.dumps(control)])


if __name__ == '__main__': unittest.main()
