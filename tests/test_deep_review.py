"""Reproduced integration defects found by deep source review, not E2E evidence."""
from copy import deepcopy
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys

import httpx
import pytest
from fastapi.testclient import TestClient

from common.config import load_settings
from hub import logger, router
from scripts import compare_results as compare
from services.academic.app import create_app

ROOT=Path(__file__).resolve().parents[1]
EVENT=json.loads((ROOT/'data/examples/academic_event.json').read_text(encoding='utf-8'))
CASES=json.loads((ROOT/'data/test_cases.json').read_text(encoding='utf-8'))


def good_records():
    return dict(profile='p2p_3app',
        registrations=[dict(event_id='e',registration_id='r',student_id='SV001',course_code='THHT01',semester='2026-1',integration_status='SUCCESS')],
        enrollments=[dict(enrollment_id='l',event_id='e',registration_id='r',learner_code='SV001',full_name='Sinh viên giả lập 01',class_id='THHT01',semester='2026-1',status='ENROLLED')],
        invoices=[dict(invoice_id='f',event_id='e',registration_id='r',payer_id='SV001',course_ref='THHT01',semester='2026-1',credits=3,unit_price=500000,amount=1500000,currency='VND',status='CREATED')])


@pytest.mark.parametrize('target,field,value',[
    ('enrollments','full_name','Tên người học khác'),('enrollments','status','FAILED'),
    ('enrollments','enrollment_id',''),('invoices','currency','USD'),
    ('invoices','status','CANCELLED'),('invoices','invoice_id',None)])
def test_reconciliation_rejects_corrupt_business_fields(target,field,value):
    data=good_records()
    assert compare.reconcile_records(**data)['summary']['matched_registrations']==1
    data[target][0][field]=value
    report=compare.reconcile_records(**data)
    assert report['summary']['mismatched_registrations']==1


@pytest.mark.parametrize('duplicate',['event','registration'])
def test_reconciliation_rejects_duplicate_academic_identity(duplicate):
    data=good_records()
    clone=deepcopy(data['registrations'][0])
    if duplicate=='registration':
        clone['event_id']='e2'
        for service in ('enrollments','invoices'):
            other=deepcopy(data[service][0]);other['event_id']='e2'
            data[service].append(other)
    data['registrations'].append(clone)
    assert compare.reconcile_records(**data)['summary']['validation_errors']


@pytest.mark.parametrize('value',['nan','inf','-inf'])
def test_hub_rejects_nonfinite_timeout(monkeypatch,value):
    monkeypatch.setenv('HUB_TARGET_TIMEOUT',value)
    with pytest.raises(ValueError):router._get_timeout_seconds()


@pytest.mark.parametrize('malformed',[{'target':'finance','mapper':'map_finance_payload'},'invalid-row'])
def test_all_routes_are_checked_before_any_http_call(monkeypatch,malformed):
    monkeypatch.setenv('HUB_TARGET_TIMEOUT','2')
    called=[]
    routes=[dict(target='lms',endpoint='/enrollments',mapper='map_lms_payload'),malformed]
    def transport(request):
        called.append(str(request.url))
        return httpx.Response(201,json=dict(event_id=EVENT['event_id'],registration_id=EVENT['registration_id'],enrollment_id='l',status='ENROLLED'))
    with httpx.Client(transport=httpx.MockTransport(transport)) as client:
        with pytest.raises(ValueError):router.route_registration_event(EVENT,routes=routes,http_client=client)
    assert called==[]


def test_hub_four_app_flag_cannot_silently_omit_notification(tmp_path,monkeypatch):
    monkeypatch.setenv('ENABLE_NOTIFICATION','1')
    path=tmp_path/'routes.json'
    config=json.loads((ROOT/'hub/routes.json').read_text(encoding='utf-8'))
    config['routes']['COURSE_REGISTERED']=[r for r in config['routes']['COURSE_REGISTERED'] if r['target']!='notification']
    path.write_text(json.dumps(config),encoding='utf-8')
    with pytest.raises(ValueError,match='notification'):router.load_routes('COURSE_REGISTERED',path)


def test_hub_rejects_flag_outside_shared_zero_one_contract(monkeypatch):
    monkeypatch.setenv('ENABLE_NOTIFICATION','yes')
    with pytest.raises(ValueError):router.load_routes('COURSE_REGISTERED')


@pytest.mark.parametrize('consumer',['hub','comparison'])
def test_url_alias_conflict_is_rejected_in_every_consumer(monkeypatch,consumer):
    monkeypatch.setenv('LMS_URL','http://localhost:8002')
    monkeypatch.setenv('LMS_BASE_URL','http://localhost:9002')
    if consumer=='hub':
        with pytest.raises(ValueError):router._get_target_base_url('lms')
    else:
        with pytest.raises(ValueError):compare.build_service_urls()


@pytest.mark.parametrize('operation',['write','read'])
def test_hub_logger_closes_each_connection(tmp_path,monkeypatch,operation):
    monkeypatch.setenv('HUB_LOG_DB_PATH',str(tmp_path/'logs.db'))
    original=logger._connect;opened=[]
    def connect():
        conn=original();opened.append(conn);return conn
    monkeypatch.setattr(logger,'_connect',connect)
    if operation=='write':logger.record_delivery('e','lms','SUCCESS',201,None,1)
    else:logger.list_deliveries()
    try:
        for conn in opened:
            with pytest.raises(sqlite3.ProgrammingError,match='closed'):conn.execute('SELECT 1')
    finally:
        for conn in opened:conn.close()


def test_importing_notification_does_not_create_database(tmp_path):
    db=tmp_path/'notification.db'
    env=dict(os.environ,NOTIFICATION_DB_PATH=str(db),PYTHONUTF8='1')
    result=subprocess.run([sys.executable,'-c','import services.notification.app'],cwd=ROOT,env=env,capture_output=True,timeout=20)
    assert result.returncode==0,result.stderr
    assert not db.exists()


@pytest.mark.parametrize('body',[[],{}, {'items':{}}, {'items':[None]}])
def test_reconciliation_rejects_malformed_list_api(monkeypatch,body):
    monkeypatch.setattr(compare,'fetch_json',lambda *a,**k:body)
    with pytest.raises(RuntimeError,match='items'):
        compare.fetch_and_reconcile(profile='p2p_3app')


@pytest.mark.parametrize('index',range(6))
def test_seeded_invalid_case_messages_match_actual_academic_api(tmp_path,index):
    case=CASES['invalid_registrations'][index]
    app=create_app(db_path=tmp_path/'academic.db',settings=load_settings({}))
    with TestClient(app) as client:
        response=client.post('/registrations',json=case['request'])
        assert response.status_code==case['expected']['http_status']
        assert response.json()['error']['message']==case['expected']['error_message']
        assert client.get('/registrations').json()['items']==[]
