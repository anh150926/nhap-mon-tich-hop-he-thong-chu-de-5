"""Independent real HTTP audit of every provided valid/invalid Academic input."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import argparse,json,os,shutil,socket,sys

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
from p2p_support import P2PCluster
from scripts.compare_results import fetch_and_reconcile

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',type=Path,required=True)
out=parser.parse_args().output.resolve()
out.mkdir(parents=True,exist_ok=False)
cases=json.loads((ROOT/'data/test_cases.json').read_text(encoding='utf-8'))
results=[]
for profile in ['p2p_3app','hub_3app','p2p_4app','hub_4app']:
    dest=out/profile;dest.mkdir()
    with TemporaryDirectory(prefix='deep-seed-') as tmp:
        cluster=P2PCluster(Path(tmp)/profile,notification='4app' in profile,
                           architecture='HUB' if profile.startswith('hub') else 'P2P')
        with cluster:
            ids=[]
            for case in cases['valid_registrations']:
                response=cluster.request('POST','academic','/registrations',case['request'])
                assert response.status_code==201,response.text
                body=response.json();assert body['integration_status']=='SUCCESS'
                ids.append(dict(case=case['case_id'],event_id=body['event_id'],registration_id=body['registration_id']))
                snapshot=cluster.snapshot(event_id=body['event_id'])
                assert snapshot['lms'][0]['full_name']==case['expected']['student_name']
                assert snapshot['finance'][0]['amount']==case['expected']['amount']
            snapshot=cluster.snapshot()
            for case in cases['invalid_registrations']:
                response=cluster.request('POST','academic','/registrations',case['request'])
                assert response.status_code==422,response.text
                assert response.json()['error']['message']==case['expected']['error_message']
                assert cluster.snapshot()==snapshot
            duplicate=cluster.request('POST','academic','/registrations',cases['valid_registrations'][0]['request'])
            assert duplicate.status_code==409
            assert cluster.snapshot()==snapshot
            with patch.dict(os.environ,cluster.env):
                report=fetch_and_reconcile(profile=profile)
            assert report['summary']['matched_registrations']==5,report
            assert report['summary']['validation_errors']==[]
            assert report['summary']['mismatched_registrations']==0
            assert not any(report['summary']['orphan_event_ids'].values())
        for url in cluster.urls.values():
            with socket.socket() as sock:
                sock.settimeout(.2)
                assert sock.connect_ex(('127.0.0.1',int(url.rsplit(':',1)[1])))!=0
        for log in cluster.directory.glob('*.log'):shutil.copy2(log,dest/(log.stem+'.txt'))
        result=dict(profile=profile,status='passed',valid_registrations=5,invalid_inputs=6,
                    duplicate_http_status=409,ids=ids,reconciliation=report,cleanup=cluster.cleanup,ports_closed=True)
        (dest/'case.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        (dest/'exchanges.json').write_text(json.dumps(cluster.exchanges,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        results.append(result)
        print(json.dumps(dict(profile=profile,status='passed',registrations=5),ensure_ascii=False),flush=True)
(out/'summary.json').write_text(json.dumps(dict(status='passed',transport='real_localhost_http',
    profiles=4,valid_registrations=20,invalid_inputs=24,duplicates=4,results=results),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
