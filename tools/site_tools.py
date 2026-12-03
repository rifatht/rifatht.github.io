"""Standard-library-only preview, validation, staging and opt-in deployment."""
import argparse, base64, hashlib, http.server, json, os, re, shutil, subprocess, tempfile, threading, webbrowser
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
ROOT=Path(__file__).resolve().parents[1]
PUBLIC=ROOT/'public-files.json'
RETIRED_APPS=['geoai', 'geoprocess', 'urbanaccess', 'climaterisk', 'spatialequity', 'geopilot']
RETIRED_FILES={'lab/geoprocess/index.html', 'lab/data/urban_nodes.zip', 'lab/data/climaterisk.zip', 'lab/validation.json', 'lab/vector-demos.js', 'lab/data/geoprocess.json', 'lab/data/urbanaccess.json', 'lab/vector-adapter.js', 'lab/spatialequity/index.html', 'lab/tests.cjs', 'lab/urbanaccess/index.html', 'lab/regional_browser_test.py', 'lab/workspace.js', 'lab/geoai/index.html', 'lab/data/terrasense.json', 'lab/geopilot/index.html', 'lab/expected-results.json', 'lab/research-map.js', 'lab/data/geoai.zip', 'lab/data/climaterisk.json', 'lab/data/spatialequity.json', 'lab/data/city_geoai.zip', 'lab/data/city_nodes.zip', 'lab/basemap_browser_test.py', 'lab/climaterisk/index.html', 'lab/data/geoai.json', 'lab/config.js', 'lab/benchmark.py', 'lab/data/city_risk.zip', 'lab/data/geoprocess.zip', 'lab/data/urban_roads.zip', 'lab/data/spatialequity.zip', 'lab/benchmark-results.txt', 'lab/engine.js'}
class Links(HTMLParser):
    def __init__(self): super().__init__(); self.urls=[]
    def handle_starttag(self, tag, attrs):
        self.urls.extend(v for k,v in attrs if k in ('href','src','poster') and v)

def paths():
    names=json.loads(PUBLIC.read_text(encoding='utf-8'))
    if len(names)!=len(set(names)): raise ValueError('Duplicate public paths')
    if any(Path(n).suffix.lower()=='.pdf' or n=='assets/img/trip-reduction-poster.webp' for n in names): raise ValueError('Private academic document must not be publicly staged')
    for name in names:
        p=Path(name)
        if p.is_absolute() or '..' in p.parts or '\\' in name or not (ROOT/p).is_file() or (ROOT/p).resolve()!=ROOT/p:
            raise ValueError('Missing or unsafe public file: '+name)
    return names

def check():
    names=paths(); allowed=set(names); missing=[]; total=0
    for name in names:
        if not name.endswith('.html'): continue
        parser=Links();parser.feed((ROOT/name).read_text(encoding='utf-8'))
        for url in parser.urls:
            u=urlsplit(url)
            if u.scheme or u.netloc or not u.path: continue
            target=(ROOT/(unquote(u.path).lstrip('/')) if u.path.startswith('/') else ROOT/Path(name).parent/unquote(u.path)).resolve()
            if target.is_dir(): target=target/'index.html'
            total+=1
            try: rel=target.relative_to(ROOT).as_posix()
            except ValueError: rel='OUTSIDE SITE'
            if rel not in allowed: missing.append(f'{name} -> {url}')
    if missing: raise ValueError('Unpublished local links:\n'+'\n'.join(missing))
    js=(ROOT/'lab/map/data/embedded-shapefiles.js').read_text(encoding='utf-8')
    obj=json.loads(js.split('window.EMBEDDED_SHAPEFILES = ',1)[1].strip().removesuffix(';'))
    for key in ('demo_areas','demo_roads','demo_sites','world_countries','south_asia_boundaries'):
        if base64.b64decode(obj[key],validate=True)!=(ROOT/f'lab/map/data/{key}.zip').read_bytes(): raise ValueError('Embedded ZIP mismatch: '+key)
    for key in ('city_proximity','city_links'):
        if base64.b64decode(obj[key],validate=True)!=(ROOT/f'lab/data/{key}.zip').read_bytes(): raise ValueError('Embedded city ZIP mismatch: '+key)
    for script, prefix, directory, suffix in [('lab/terrasense/embedded-tiffs.js','window.TERRA_DEMOS=','lab/terrasense','')]:
        embedded=json.loads((ROOT/script).read_text(encoding='utf-8').split(prefix,1)[1].strip().removesuffix(';'))
        for key,data in embedded.items():
            name=f'{directory}/{key}{suffix}'
            if name not in allowed or base64.b64decode(data,validate=True)!=(ROOT/name).read_bytes(): raise ValueError('Embedded demo mismatch: '+name)
    size=sum((ROOT/n).stat().st_size for n in names)
    print(f'PASS: {len(names)} public files; {total} local HTML references; embedded ZIP/TIFF demos verified; {size/1024**2:.1f} MiB.',flush=True)
    return names

def stage(dest):
    names=check(); dest=Path(dest).resolve()
    if dest==ROOT or ROOT in dest.parents and dest.name!='_site': raise ValueError('Use a separate directory or _site.')
    if dest.exists() and any(dest.iterdir()): raise ValueError('Staging destination must be empty: '+str(dest))
    dest.mkdir(parents=True,exist_ok=True)
    for name in names:
        target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,target)
    return dest

def preview(port, open_browser):
    with tempfile.TemporaryDirectory(prefix='rht-preview-') as temp:
        dest=stage(Path(temp)/'site')
        from functools import partial
        handler=partial(http.server.SimpleHTTPRequestHandler,directory=str(dest))
        try: server=http.server.ThreadingHTTPServer(('127.0.0.1',port),handler)
        except OSError:
            print('Requested port unavailable; selecting a free port.',flush=True)
            server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler)
        with server:
            base=f'http://127.0.0.1:{server.server_port}/'
            print('Academic website: '+base+'\nMap Studio: '+base+'lab/map/\nPress Ctrl+C to stop. Restart after editing source files.',flush=True)
            if open_browser: threading.Timer(.4,lambda:webbrowser.open(base)).start()
            try: server.serve_forever()
            except KeyboardInterrupt: print('\nServer stopped.')

def git(*args,capture=True):
    r=subprocess.run(['git',*args],cwd=ROOT,text=True,check=True,stdout=subprocess.PIPE if capture else None)
    return r.stdout.strip() if capture else ''

def deploy():
    check()
    if not shutil.which('git'): raise ValueError('Git not found. Install Git for Windows or use GitHub Desktop; see DEPLOYMENT.md.')
    if Path(git('rev-parse','--show-toplevel')).resolve()!=ROOT: raise ValueError('Copy the release into the root of your cloned website repository first.')
    remote=git('remote','get-url','origin')
    if not re.fullmatch(r'(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)rifatht/rifatht\.github\.io(?:\.git)?/?',remote,re.I): raise ValueError('Origin is not the expected rifatht/rifatht.github.io repository. Nothing pushed.')
    branch=git('branch','--show-current')
    remote_head=git('ls-remote','--symref','origin','HEAD'); m=re.search(r'ref: refs/heads/(\S+)\s+HEAD',remote_head)
    if not m or branch!=m.group(1): raise ValueError('Switch to the existing remote default branch before deployment.')
    if git('diff','--cached','--name-only'): raise ValueError('Already-staged changes exist; review and commit/unstage them first.')
    retired=[n for n in git('ls-files','assets').splitlines() if Path(n).suffix.lower()=='.pdf' or n=='assets/img/trip-reduction-poster.webp']
    if retired: raise ValueError('Retired private assets still tracked. Remove and commit these using GitHub Desktop or git rm before running this helper:\n'+'\n'.join(retired))
    retired_apps=[n for n in git('ls-files','lab').splitlines() if n in RETIRED_FILES or any(n.startswith('lab/'+a+'/') for a in RETIRED_APPS)]
    if retired_apps: raise ValueError('Retired app files are still tracked. Remove these exact paths and commit the deletions before deployment:\n'+'\n'.join(retired_apps))
    names=[*paths(),'public-files.json','release-sha256.json','requirements.txt','START_LOCAL.bat','DEPLOY_TO_GITHUB.bat','tools/site_tools.py','tools/run_python.bat','.github/workflows/pages.yml','.gitignore','.gitattributes']
    names=list(dict.fromkeys(names))
    print('Target:',remote,'branch:',branch,'\nOnly listed release files will be staged. Other local files are not included. Review public content before continuing.')
    if input('Type DEPLOY to stage and review changes: ')!='DEPLOY': print('Cancelled.');return
    git('add','--',*names,capture=False)
    git('diff','--cached','--stat',capture=False)
    if input('Type PUSH to commit and push these files: ')!='PUSH': print('Cancelled; staged changes remain for review.');return
    if git('diff','--cached','--name-only'): git('commit','-m','Update academic website and Map Studio',capture=False)
    git('push','origin',branch,capture=False)
    print('Push completed. Check GitHub Actions and Pages settings; this does not verify publication.')

def main():
    parser=argparse.ArgumentParser(); sub=parser.add_subparsers(dest='cmd',required=True)
    sub.add_parser('check'); sub.add_parser('deploy'); s=sub.add_parser('stage');s.add_argument('destination');p=sub.add_parser('preview');p.add_argument('--port',type=int,default=8000);p.add_argument('--no-browser',action='store_true');a=parser.parse_args()
    try:
        if a.cmd=='check':check()
        elif a.cmd=='stage':stage(a.destination)
        elif a.cmd=='preview':preview(a.port,not a.no_browser)
        else:deploy()
    except (ValueError,OSError,subprocess.CalledProcessError) as e: print('ERROR:',e,flush=True);raise SystemExit(1)
if __name__=='__main__':main()
