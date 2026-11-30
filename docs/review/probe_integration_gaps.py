"""Read-only-source audit using mocks/temp DBs; not full integration evidence."""
from pathlib import Path
import sys
import json
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
import tempfile
import gc
import hashlib
import subprocess
from datetime import datetime, timezone, timedelta
from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
from hub.app import create_app
from hub.router import route_registration_event
from services.lms.repository import create_or_get_enrollment,initialize_database

event=json.loads((ROOT/'data/examples/academic_event.json').read_text(encoding='utf-8'))
def fake_route(value):
    return dict(event_id=value['event_id'],registration_id=value['registration_id'],integration_status='SUCCESS',deliveries=[])
checks=[]
with patch('hub.app.route_registration_event',side_effect=fake_route) as route:
    with TestClient(create_app()) as client:
        for name,kind in [('hub_accepts_boolean_credits','boolean'),('hub_accepts_missing_recipient','recipient')]:
            test=json.loads(json.dumps(event))
            if kind=='boolean':test['payload']['credits']=True
            else:del test['payload']['notification_recipient']
            before=route.call_count
            response=client.post('/events/register',json=test)
            checks.append(dict(id=name,method='API schema with dispatcher mock',expected_http=422,
                               observed_http=response.status_code,dispatched=route.call_count>before))
with httpx.Client(transport=httpx.MockTransport(lambda request:httpx.Response(201,json={'ok':True}))) as client:
    body=route_registration_event(event,http_client=client)
    checks.append(dict(id='hub_accepts_wrong_ack',method='router with HTTP MockTransport, no real targets',
                       expected='FAILED or failed deliveries for invalid ACK',observed=body))

with tempfile.TemporaryDirectory() as directory:
    database=str(Path(directory)/'lms.db')
    initialize_database(database)
    payload=dict(event_id=event['event_id'],registration_id=event['registration_id'],learner_code='SV001',
                 class_id='THHT01',full_name='Sinh viên giả lập 01',semester='2026-1')
    def submit(_):
        try:return create_or_get_enrollment(database,payload)[0]
        except Exception as exc:return type(exc).__name__
    with ThreadPoolExecutor(max_workers=16) as executor:
        outcomes=list(executor.map(submit,range(32)))
    checks.append(dict(id='lms_concurrent_duplicates',method='32 direct repository calls, 16 threads, temp SQLite',
                       expected='1 created + 31 duplicate; no exception',observed={state:outcomes.count(state) for state in set(outcomes)}))
    # sqlite connection context managers commit/rollback, but TV2 does not close them.
    # Explicit GC here only permits cleanup of the probe's disposable database.
    gc.collect()
source_files=('hub/app.py','hub/router.py','services/lms/repository.py')
unresolved=[]
for check in checks:
    if 'expected_http' in check and check['expected_http']!=check['observed_http']:
        unresolved.append(check['id'])
    elif check['id']=='hub_accepts_wrong_ack' and any(d['status']=='SUCCESS' for d in check['observed']['deliveries']):
        unresolved.append(check['id'])
    elif check['id']=='lms_concurrent_duplicates' and check['observed']!={'created':1,'duplicate':31}:
        unresolved.append(check['id'])
reviewed_at=datetime.now(timezone(timedelta(hours=7))).isoformat()
try:
    revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True,stderr=subprocess.DEVNULL).strip()
except (OSError,subprocess.CalledProcessError):
    revision=None
result=dict(review_date=reviewed_at[:10],reviewed_at=reviewed_at,git_head=revision,scope='member-module characterization only; current source hashes below, source files unchanged by probe',
            source_sha256={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in source_files},
            unresolved_findings=unresolved,checks=checks)
out=ROOT/'evidence/integration_review_20261201/member_findings.json'
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=True))
