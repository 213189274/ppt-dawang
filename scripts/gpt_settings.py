"""Expose only selectable model names and reasoning levels to loopback clients."""
import json,os,re,subprocess,shutil
from pathlib import Path

def codex_path():
    installed=shutil.which('codex')
    if installed or os.name!='nt':return installed
    # Explorer does not inherit the Codex desktop terminal's PATH.
    ps=Path(os.environ.get('SystemRoot',r'C:\Windows'))/'System32/WindowsPowerShell/v1.0/powershell.exe'
    try:
        base=subprocess.check_output([str(ps),'-NoProfile','-NonInteractive','-Command',
            '(Get-AppxPackage -Name OpenAI.Codex | Select-Object -First 1).InstallLocation'],
            stderr=subprocess.DEVNULL,timeout=7,creationflags=subprocess.CREATE_NO_WINDOW).decode().strip()
        if base and Path(base).is_absolute():
            exe=Path(base)/'app/resources/codex.exe'
            if exe.is_file():return str(exe)
    except (OSError,subprocess.SubprocessError,UnicodeError):pass

LEVELS={'none','minimal','low','medium','high','xhigh','max','ultra','persistent'}
def catalog(root=None):
    root=root or Path(os.environ.get('CODEX_HOME') or Path.home()/'.codex')
    try:
        import tomllib
        config=tomllib.loads((root/'config.toml').read_text('utf-8-sig'))
    except (ImportError,OSError,ValueError):config={}
    available={}
    for filename in ['models_cache.json','models_cache.codex_work_desktop.json']:
        try:
            for item in json.loads((root/filename).read_text('utf-8-sig'))['models']:
                name=item.get('slug','')
                if item.get('visibility')!='list' or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,89}',name):continue
                levels=[v['effort'] for v in item.get('supported_reasoning_levels',[]) if v.get('effort') in LEVELS]
                fast=''
                for tier in item.get('service_tiers',[]):
                    if tier.get('id')=='priority':
                        scale=re.search(r'([0-9]+(?:\.[0-9]+)?)x',tier.get('description',''))
                        fast=scale.group(1)+'×' if scale else 'Fast'
                available[name]={'fast':fast,'levels':levels,'default':item.get('default_reasoning_level') if item.get('default_reasoning_level') in levels else ''}
        except (OSError,ValueError,KeyError,AttributeError,TypeError):pass
        if available:break
    model=config.get('model','')
    if model not in available:model=''
    effort=config.get('model_reasoning_effort','')
    return dict(models=available,speed=config.get("service_tier") if config.get("service_tier") in ("priority","default") else "",model=model,effort=effort if effort in available.get(model,{}).get('levels',[]) else '')

def options(provider,payload):
    name=payload.get('model','');effort=payload.get('effort','')
    speed=payload.get('speed','')
    if not name and not effort and not speed:return []
    if provider!='codex' or not isinstance(name,str) or not isinstance(effort,str):raise ValueError('model')
    cat=catalog()['models']
    if name not in cat or (effort and effort not in cat[name]['levels']):raise ValueError('model')
    if speed not in ('','default','priority') or (speed=='priority' and not cat[name]['fast']):raise ValueError('speed')
    return (['-c','service_tier="'+speed+'"'] if speed else [])+['--model',name]+(['-c','model_reasoning_effort="'+effort+'"'] if effort else [])

def status():
    data=catalog();cmd=codex_path();state='missing'
    if cmd:
        try:
            result=subprocess.run([cmd,'login','status'],capture_output=True,timeout=12,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            state='signed-out' if result.returncode else ('chatgpt' if b'chatgpt' in (result.stdout+result.stderr).lower() else 'signed-in')
        except (OSError,subprocess.SubprocessError):state='unknown'
    return dict(data,login=state)

