#!/usr/bin/env python3
"""Only --validate is permitted locally. --run refuses non-GitHub macOS runners."""
import argparse, hashlib, json, os, pathlib, plistlib, re, signal, subprocess, sys, tarfile, time, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / 'config.json').read_text())
ART = ROOT / 'artifacts'

def command(args, *, cwd=ROOT, timeout=60, env=None):
    return subprocess.run(args, cwd=cwd, env=env, check=True, capture_output=True, text=True, timeout=timeout).stdout

def validate():
    import ast, xml.etree.ElementTree as ET
    ast.parse((ROOT/'run.py').read_text())
    w=json.loads((ROOT.parents[1]/'.github/workflows/pr51-ios-voiceover-once.yml').read_text())
    assert w['on']=={'push':{'branches':['qa/pr51-voiceover-3f2ad06']}}
    assert w['permissions']=={'contents':'read'}
    assert w['jobs']['voiceover']['runs-on']=='xcode-27'
    assert w['jobs']['voiceover']['timeout-minutes']==55
    assert w['jobs']['voiceover']['strategy']['matrix']['selection']==['home', 'search', 'favorites', 'profile']
    checkouts=[s for s in w['jobs']['voiceover']['steps'] if s.get('uses','').startswith('actions/checkout@')]
    assert len(checkouts)==2 and all(s['with']['persist-credentials'] is False for s in checkouts)
    assert checkouts[1]['with']['ref']==CONFIG['targetSha']
    swift_qa=(ROOT/'VoiceOverUITests/PR51VoiceOverTests.swift').read_text()
    assert '"targetSHA": "'+CONFIG['targetSha']+'"' in swift_qa, 'Swift report SHA differs from checkout'
    assert 'pull_request' not in w['on']
    ET.parse(ROOT/'VoiceOverQA.xcodeproj/xcshareddata/xcschemes/VoiceOverQA.xcscheme')
    command(['plutil','-lint',str(ROOT/'VoiceOverQA.xcodeproj/project.pbxproj')])
    command(['node','--check',str(ROOT/'mock.mjs')]); command(['node','--check',str(ROOT/'loopback.cjs')])
    cache=ROOT/'.validation-cache'; cache.mkdir(exist_ok=True)
    for p in [ROOT/'QAHost/AppDelegate.swift',ROOT/'VoiceOverUITests/PR51VoiceOverTests.swift']:
        command(['swiftc','-frontend','-parse','-module-cache-path',str(cache),str(p)])
    return {'status':'LOCAL_SYNTAX_PASS','scope':'JSON/YAML structure, project plist/scheme, Node syntax, Swift parse only', 'xcode27Typecheck':'UNVERIFIED','voiceOver':'UNVERIFIED'}

def fetch(url, timeout=15):
    with urllib.request.urlopen(url,timeout=timeout) as r: return r.read()

def wait_url(url, deadline, predicate=lambda b:True):
    while time.monotonic()<deadline:
        try:
            b=fetch(url,timeout=2)
            if predicate(b): return b
        except Exception: pass
        time.sleep(0.5)
    raise RuntimeError('bounded readiness timeout: '+url)

def run(target):
    ART.mkdir(exist_ok=True)
    result={'status':'BLOCKED','targetSHA':CONFIG['targetSha'],'humanAudioListening':'UNVERIFIED'}
    processes=[]; device=None; created=False
    selections={"home":["ホーム","testHomeSpeech"],"search":["検索","testSearchSpeech"],"favorites":["お気に入り","testFavoritesSpeech"],"profile":["マイページ","testProfileSpeech"]}
    try:
        scenario=os.getenv('QA_SELECTION')
        assert scenario in selections, 'missing or invalid QA_SELECTION'
        title, test_method=selections[scenario]
        result['scenario']=scenario
        assert os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('RUNNER_OS')=='macOS', 'only disposable GitHub macOS runner allowed'
        assert os.getenv('GITHUB_REPOSITORY_VISIBILITY')=='public', 'standard public-repository runner required'
        assert command(['node','--version']).startswith('v24.'), 'Node 24 required'
        version=command(['xcodebuild','-version']); assert re.search(r'Xcode 27\.',version), 'Xcode 27 required'
        assert command(['git','rev-parse','HEAD'],cwd=target).strip()==CONFIG['targetSha'], 'wrong product SHA'
        assert command(['git','status','--porcelain','--untracked-files=normal'],cwd=target).strip()=='', 'product checkout must be clean'
        assert json.loads((target/'mobile/package.json').read_text())['dependencies']['expo'].startswith('~57.'), 'SDK mismatch'
        env={k:v for k,v in os.environ.items() if k in ['PATH','HOME','TMPDIR','DEVELOPER_DIR','LANG','LC_ALL','USER','LOGNAME','SHELL']}
        env.update({'CI':'1','EXPO_NO_TELEMETRY':'1','EXPO_NO_DOTENV':'1','EXPO_OFFLINE':'1','EXPO_PUBLIC_API_BASE_URL':'http://127.0.0.1:8799'})
        (ART/'environment.json').write_text(json.dumps({'xcode':version,'swVers':command(['sw_vers']),'node':command(['node','--version']),'runnerImage':os.getenv('ImageVersion'),'config':CONFIG},indent=2))
        for name in ['mobile/src/app/(tabs)/_layout.tsx','mobile/package-lock.json']:
            result.setdefault('sourceHashes',{})[name]=hashlib.sha256((target/name).read_bytes()).hexdigest()
        runtime_data=json.loads(command(['xcrun','simctl','list','runtimes','--json']))
        runtimes=[x for x in runtime_data['runtimes'] if x.get('isAvailable') and x.get('version','').startswith('27.') and 'iOS' in x['name']]
        assert runtimes, 'iOS 27 simulator runtime missing'
        # Fresh single-job runner. Prefer iOS 27.0 rather than the timed-out 27.2.
        chosen=next((x for x in runtimes if x['version']=='27.0'),runtimes[0])
        available=json.loads(command(['xcrun','simctl','list','devices','--json']))['devices'].get(chosen['identifier'],[])
        stock=next((x for x in available if x.get('isAvailable') and x['name']=='iPhone 17' and x['state']=='Shutdown'),None)
        if stock:
            device=stock['udid']
        else:
            types=json.loads(command(['xcrun','simctl','list','devicetypes','--json']))['devicetypes']
            kind=next(x['identifier'] for x in types if x['name']=='iPhone 17')
            device=command(['xcrun','simctl','create','PR51-VoiceOver-QA',kind,chosen['identifier']]).strip()
            created=True
        result['simulator']={'udid':device,'runtime':chosen['identifier'],'usedRunnerStock':bool(stock)}
        command(['xcrun','simctl','boot',device],timeout=90)
        with (ART/'simulator-boot.log').open('w') as f:
            subprocess.run(['xcrun','simctl','bootstatus',device,'-b'],stdout=f,stderr=subprocess.STDOUT,text=True,check=True,timeout=360)
        archive=ROOT/'Expo-Go-57.0.9.tar.gz'
        if not archive.exists():
            command(['curl','--fail','--location','--silent','--show-error','--connect-timeout','20','--max-time','240','--retry','2','--retry-max-time','300',CONFIG['expoGoURL'],'--output',str(archive)],timeout=315)
        assert hashlib.sha256(archive.read_bytes()).hexdigest()==CONFIG['expoGoSHA256'], 'Expo Go checksum mismatch'
        app=ROOT/'runtime/ExpoGo.app'; app.mkdir(parents=True,exist_ok=False)
        with (ART/'expo-extract.log').open('w') as extract_log:
            subprocess.run(['tar','-xzf',str(archive),'-C',str(app)],cwd=ROOT,stdout=extract_log,stderr=subprocess.STDOUT,check=True,timeout=150)
        info=plistlib.loads((app/'Info.plist').read_bytes())
        assert info['CFBundleIdentifier']==CONFIG['bundleId'] and info['CFBundleShortVersionString']==CONFIG['expoGoVersion'] and info.get('DTPlatformName')=='iphonesimulator', 'wrong Expo Go simulator app'
        command(['xcrun','simctl','install',device,str(app)],timeout=150)
        with (ART/'npm-ci.log').open('w') as npm_log:
            subprocess.run(['npm','ci','--no-audit','--no-fund','--loglevel=http'],cwd=target/'mobile',env=env,stdout=npm_log,stderr=subprocess.STDOUT,check=True,timeout=600)
        for name,args,cwd,extra in [('mock',['node',str(ROOT/'mock.mjs')],ROOT,{}),('metro',['node','node_modules/expo/bin/cli','start','--go','--host','localhost','--port','8081'],target/'mobile',{'NODE_OPTIONS':'--require='+str(ROOT/'loopback.cjs'),'REACT_NATIVE_PACKAGER_HOSTNAME':'127.0.0.1'})]:
            f=(ART/(name+'.log')).open('w'); p=subprocess.Popen(args,cwd=cwd,env={**env,**extra},stdout=f,stderr=subprocess.STDOUT,start_new_session=True);f.close();processes.append(p)
        wait_url('http://127.0.0.1:8799/__qa/status',time.monotonic()+45)
        metro_started=time.monotonic()
        try:
            wait_url('http://127.0.0.1:8081/status',metro_started+240,lambda b:b'packager-status:running' in b)
        finally:
            result['metroReadiness']={'seconds':round(time.monotonic()-metro_started,1),'processExit':processes[-1].poll()}
            try:
                s=subprocess.run(['lsof','-nP','-iTCP:8081','-sTCP:LISTEN'],capture_output=True,text=True,timeout=8)
                (ART/'metro-readiness-sockets.txt').write_text(s.stdout+s.stderr)
            except Exception: pass
        sockets=command(['lsof','-nP','-iTCP:8081','-sTCP:LISTEN']); (ART/'metro-sockets.txt').write_text(sockets)
        assert '127.0.0.1:8081' in sockets and '*:8081' not in sockets, 'Metro must listen only on loopback'
        command(['xcrun','simctl','launch',device,CONFIG['bundleId']],timeout=150)
        command(['xcrun','simctl','openurl',device,'exp://127.0.0.1:8081'],timeout=150)
        # SDK 57 may defer routes to lazy bundles. The clean fixed SHA, the
        # loopback-only server and the real app's GET are the identity evidence.
        try: command(['xcrun','simctl','io',device,'screenshot',str(ART/'expo-after-open.png')],timeout=12)
        except Exception: pass
        args=['xcodebuild','test','-project',str(ROOT/'VoiceOverQA.xcodeproj'),'-scheme','VoiceOverQA','-destination','platform=iOS Simulator,id='+device,'-destination-timeout','60','-derivedDataPath',str(ROOT/'derived-data'),'-resultBundlePath',str(ART/'VoiceOver.xcresult'),'-parallel-testing-enabled','NO','-only-testing:VoiceOverUITests/PR51VoiceOverTests/'+test_method,'-test-timeouts-enabled','YES','-default-test-execution-time-allowance','360','-maximum-test-execution-time-allowance','360','CODE_SIGNING_ALLOWED=NO']
        code=None
        with (ART/'xcodebuild.log').open('w') as trace:
            try:
                code=subprocess.run(args,env=env,stdout=trace,stderr=subprocess.STDOUT,text=True,timeout=780).returncode
            except subprocess.TimeoutExpired:
                result['xcodeProcessTimedOut']=True
        log=(ART/'xcodebuild.log').read_text(errors='replace')
        reports=[]
        for line in log.splitlines():
            if 'VOQA_REPORT_JSON=' in line:
                try: reports.append(json.JSONDecoder().raw_decode(line.split('VOQA_REPORT_JSON=',1)[1])[0])
                except ValueError: pass
        assert reports, 'no real VoiceOver service report; build/service/launch failure'
        evidence=reports[-1]; result.update(evidence)
        if code!=0 and result['status']=='PASS': result.update(status='BLOCKED',reason='xcodebuild failed despite speech report')
        assert command(['git','diff','--name-only','HEAD'],cwd=target).strip()=='', 'tracked product source changed during QA'
        if result['status']=='PASS':
            assert evidence.get('testedBundleId')==CONFIG['bundleId'] and evidence.get('targetSHA')==CONFIG['targetSha']
            assert evidence.get('roleObserved') is True, 'tab roles were not observed'
            assert evidence.get('selectedScenario')==title, 'wrong selected scenario'
            assert len(evidence.get('observations',[]))==4, 'incomplete VoiceOver observation set'
    except Exception as e:
        result.update(status='BLOCKED',reason=str(e))
    finally:
        try:
            mock_status=fetch('http://127.0.0.1:8799/__qa/status',timeout=3)
            (ART/'mock-status.json').write_bytes(mock_status)
            if result['status']=='PASS' and not any(x['method']=='GET' and x['path']=='/api/v1/circles' for x in json.loads(mock_status)['requests']):
                result.update(status='BLOCKED',reason='no actual app GET at the loopback mock API')
        except Exception:
            if result['status']=='PASS': result.update(status='BLOCKED',reason='mock app receipt missing')
        if device and result['status']!='PASS':
            try: command(['xcrun','simctl','io',device,'screenshot',str(ART/'expo-blocked.png')],timeout=12)
            except Exception: pass
        for p in processes:
            try: os.killpg(p.pid,signal.SIGTERM); p.wait(timeout=5)
            except Exception: pass
        if device:
            for verb in (['shutdown','delete'] if created else ['shutdown']):
                try: command(['xcrun','simctl',verb,device],timeout=25)
                except Exception: pass
        (ART/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
        print(json.dumps(result,ensure_ascii=False))
    return 0 if result['status']=='PASS' else 1

if __name__=='__main__':
    p=argparse.ArgumentParser(); group=p.add_mutually_exclusive_group(required=True); group.add_argument('--validate',action='store_true');group.add_argument('--run',action='store_true');p.add_argument('--target',type=pathlib.Path);a=p.parse_args()
    if a.validate:
        outcome=validate(); (ROOT/'LOCAL-VALIDATION.json').write_text(json.dumps(outcome,indent=2)+'\n'); print(json.dumps(outcome))
    else:
        if a.target is None: p.error('--run requires --target')
        sys.exit(run(a.target.resolve()))
