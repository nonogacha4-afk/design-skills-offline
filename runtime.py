import argparse, hashlib, json, os, platform, subprocess, sys, venv
from pathlib import Path
ROOT=Path(__file__).resolve().parent
GROUPS=("uv-tools","engineering","text-to-cad","mechanical-ai","geometry-extra","fea")
def sha(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def host():
    return {"system":platform.system(),"machine":platform.machine(),"python":list(sys.version_info[:2]),"implementation":platform.python_implementation()}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["collect","install"])
    p.add_argument("group",choices=GROUPS)
    p.add_argument("--env-root",type=Path,default=Path.home()/".design-skills"/"envs")
    a=p.parse_args()
    if sys.version_info[:2]!=(3,12): p.error("Python 3.12 required")
    d=ROOT/"wheelhouse"/a.group
    if a.action=="collect":
        d.mkdir(parents=True,exist_ok=False)
        req=d/"requirements.in"
        req.write_bytes((ROOT/"requirements"/(a.group+".in")).read_bytes())
        subprocess.run([sys.executable,"-m","pip","download","--only-binary=:all:","-d",str(d),"-r",str(req)],check=True)
        files={x.name:sha(x) for x in d.iterdir() if x.is_file()}
        (d/"manifest.json").write_text(json.dumps({"host":host(),"sha256":files},indent=2),encoding="utf-8")
    else:
        m=json.loads((d/"manifest.json").read_text(encoding="utf-8"))
        if m["host"]!=host(): raise RuntimeError("Platform mismatch")
        files={x.name:sha(x) for x in d.iterdir() if x.is_file() and x.name!="manifest.json" and not x.is_symlink()}
        if files!=m["sha256"]: raise RuntimeError("Wheelhouse integrity mismatch")
        dest=(a.env_root/a.group).resolve()
        if dest.exists(): raise FileExistsError(dest)
        venv.EnvBuilder(with_pip=True).create(dest)
        exe=dest/("Scripts/python.exe" if os.name=="nt" else "bin/python")
        env={k:v for k,v in os.environ.items() if not k.startswith("PIP_")}
        env.update(PIP_CONFIG_FILE=os.devnull,PIP_NO_INDEX="1",PIP_DISABLE_PIP_VERSION_CHECK="1",UV_OFFLINE="1",DO_NOT_TRACK="1",CAD_TELEMETRY="0",CAD_UPDATE_CHECK="0")
        subprocess.run([str(exe),"-m","pip","install","--no-index","--only-binary=:all:","--find-links",str(d),"-r",str(d/"requirements.in")],check=True,env=env)
        subprocess.run([str(exe),"-m","pip","check"],check=True,env=env)
        print(dest)
if __name__=="__main__": main()
