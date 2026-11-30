"""Keep handoff samples and independent Academic/Hub adapters interoperable."""
from copy import deepcopy
import json
from pathlib import Path

import pytest

from common.config import load_settings
from hub.app import CourseRegisteredEvent as HubEvent
from hub.transformers import map_finance_payload, map_lms_payload
from services.academic import hub_client, p2p_client
from services.academic.schemas import CourseRegisteredEvent as AcademicEvent
from services.lms.schemas import EnrollmentRequest

EXAMPLES=Path(__file__).resolve().parents[1]/'data/examples'


def read(name):
    return json.loads((EXAMPLES/name).read_text(encoding='utf-8'))


def test_handoff_examples_are_accepted_by_actual_service_input_models():
    event=read('academic_event.json')
    assert AcademicEvent.model_validate(event).model_dump()==event
    assert HubEvent.model_validate(event).model_dump()==event
    lms=read('lms_request.json')
    assert EnrollmentRequest.model_validate(lms).model_dump()==lms
    assert map_lms_payload(event)==lms
    assert map_finance_payload(event)==read('finance_request.json')


@pytest.mark.parametrize('course_code,credits',[('THHT01',3),('THHT02',3),('THHT03',4)])
def test_p2p_and_hub_mapping_agree_without_sharing_adapter_code(monkeypatch,course_code,credits):
    event=deepcopy(read('academic_event.json'))
    event['payload'].update(course_code=course_code,credits=credits)
    payloads={}
    def transport(url,payload,timeout):
        target='lms' if url.endswith('/enrollments') else 'finance'
        payloads[target]=payload
        return dict(status='FAILED',http_status=None,error='TEST_TRANSPORT',duration_ms=0,body=None)
    monkeypatch.setattr(p2p_client,'post_json',transport)
    p2p_client.dispatch_registration(event,load_settings({}))
    assert payloads['lms']==map_lms_payload(event)
    assert payloads['finance']==map_finance_payload(event)
    assert not {'amount','unit_price'} & payloads['finance'].keys()


@pytest.mark.parametrize('state',['success','partial','failed'])
def test_documented_hub_envelopes_work_with_real_academic_client(monkeypatch,state):
    event=read('academic_event.json')
    body=read(f'hub_response_{state}.json')
    http_status=502 if state=='failed' else 200
    monkeypatch.setattr(hub_client,'post_json',lambda *args:dict(
        status='FAILED' if state=='failed' else 'SUCCESS',http_status=http_status,
        error='HTTP_502' if state=='failed' else None,duration_ms=2,body=body))
    result=hub_client.send_registration_event(event,load_settings({'ARCH':'HUB'}))
    assert result['integration_status']==state.upper()
    assert result['deliveries']==body['deliveries']
    assert result['http_status']==(201 if state=='success' else http_status)
