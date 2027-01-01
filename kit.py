import argparse, hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile, zipfile
P=pathlib.Path
ROOT=P(__file__).resolve().parent
REPOS={"matt-pocock":"mattpocock/skills","superpowers":"obra/superpowers","ui-ux-pro-max":"nextlevelbuilder/ui-ux-pro-max-skill","mechanical-engineering":"BaratiLab/mechanical-engineering-skills","text-to-cad":"earthtojake/text-to-cad","mechanical-ai":"almightyshui/Mechanical-AI-Skill"}
PACK_CHOICES=tuple(list(REPOS.keys())+["threejs"])
THREE_VERSION="0.188.0"
THREE_FILES=(
    "build/three.module.js",
    "build/three.core.js",
    "examples/jsm/controls/OrbitControls.js",
    "examples/jsm/loaders/GLTFLoader.js",
    "examples/jsm/loaders/STLLoader.js",
    "examples/jsm/environments/RoomEnvironment.js",
    "examples/jsm/utils/BufferGeometryUtils.js",
    "LICENSE",
)
def run(*args,cwd=None):
    return subprocess.check_output(args,cwd=cwd,text=True).strip()
def sha(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def verify():
    manifest=ROOT/"SHA256.json"
    hashes=json.loads(manifest.read_text(encoding="utf-8"))
    actual={p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file() and p!=manifest}
    if actual!=set(hashes): raise RuntimeError("Unexpected or missing files")
    for rel,digest in hashes.items():
        p=ROOT/rel
        if p.is_symlink() or not p.resolve().is_relative_to(ROOT) or sha(p)!=digest: raise RuntimeError("Integrity mismatch: "+rel)
    print("Integrity OK")
def prepare(args):
    out=P(args.output).resolve()
    if out.exists(): raise FileExistsError(out)
    with tempfile.TemporaryDirectory() as tmp:
        work=P(tmp); bundle=work/"design-skills-offline"; bundle.mkdir()
        for name in ("kit.py","runtime.py","README.md","INTERNAL_AGENT.md","AGENTS.md","bundle.json","requirements"):
            p=ROOT/name
            if p.is_dir(): shutil.copytree(p,bundle/name)
            elif p.is_file(): shutil.copy2(p,bundle/name)
        catalog=[]
        for key,remote in REPOS.items():
            repo=work/key
            run("git","clone","--depth","1","https://github.com/"+remote+".git",str(repo))
            commit=run("git","rev-parse","HEAD",cwd=repo)
            upstream=bundle/"upstream"/(key+".zip"); upstream.parent.mkdir(exist_ok=True)
            run("git","archive","--format=zip","-o",str(upstream),"HEAD",cwd=repo)
            licenses=[p for p in repo.iterdir() if p.is_file() and p.name.upper().startswith(("LICENSE","NOTICE","COPYING"))]
            if not licenses: raise RuntimeError("Missing license: "+remote)
            if key=="ui-ux-pro-max":
                if args.ui_skill_dir: source=P(args.ui_skill_dir).resolve()
                else:
                    stage=work/"ui-stage"; stage.mkdir()
                    npm=shutil.which("npx.cmd") or shutil.which("npx")
                    if not npm: raise RuntimeError("npx required on preparation PC")
                    subprocess.run([npm,"--yes","ui-ux-pro-max-cli@"+args.ui_cli_version,"init","--ai","codex","--offline"],cwd=stage,check=True)
                    source=stage/".agents"/"skills"/"ui-ux-pro-max"
                dirs=[source]
            elif (repo/"SKILL.md").is_file(): dirs=[repo]
            else: dirs=sorted({p.parent for p in (repo/"skills").rglob("SKILL.md")})
            if not dirs: raise RuntimeError("No skills found: "+remote)
            entries=[]
            for src in dirs:
                if not (src/"SKILL.md").is_file(): raise RuntimeError("Missing SKILL.md: "+str(src))
                if any(p.is_symlink() for p in src.rglob("*")): raise RuntimeError("Review symlinks: "+str(src))
                name=key if src==repo or key=="ui-ux-pro-max" else src.name
                dst=bundle/"packs"/key/name
                shutil.copytree(src,dst,ignore=shutil.ignore_patterns(".git","__pycache__","node_modules",".venv"))
                for lic in licenses:
                    if not (dst/lic.name).exists(): shutil.copy2(lic,dst/lic.name)
                entries.append(name)
            catalog.append({"pack":key,"repository":remote,"commit":commit,"skills":entries})
        local_skills_root=ROOT/"local-skills"
        if local_skills_root.is_dir():
            local_entries=[]
            for src in sorted(p for p in local_skills_root.iterdir() if p.is_dir() and (p/"SKILL.md").is_file()):
                dst=bundle/"packs"/"threejs"/src.name
                shutil.copytree(src,dst,ignore=shutil.ignore_patterns(".git","__pycache__","node_modules",".venv"))
                local_entries.append(src.name)
            if local_entries:
                catalog.append({"pack":"threejs","repository":"local-bundled/threejs","commit":"bundled","skills":local_entries})
        (bundle/"catalog.json").write_text(json.dumps(catalog,indent=2),encoding="utf-8")
        npm=shutil.which("npm.cmd") or shutil.which("npm")
        if not npm: raise RuntimeError("npm required on preparation PC to bundle offline three.js vendor assets")
        three_stage=work/"three-stage"; three_stage.mkdir()
        subprocess.run([npm,"install","--no-save","--no-audit","--no-fund",f"three@{THREE_VERSION}"],cwd=three_stage,check=True)
        three_pkg=three_stage/"node_modules"/"three"
        three_dst=bundle/"vendor"/"three"
        for rel in THREE_FILES:
            src=three_pkg/rel
            if src.is_file():
                out_file=three_dst/rel
                out_file.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(src,out_file)
            elif rel!="build/three.core.js":
                raise RuntimeError("Missing required three.js asset: "+rel)
        (three_dst/"VERSION.txt").write_text(THREE_VERSION+"\n",encoding="utf-8")
        if args.with_runtime:
            for group in ("uv-tools","engineering","text-to-cad","mechanical-ai","geometry-extra","fea"):
                subprocess.run([sys.executable,str(bundle/"runtime.py"),"collect",group],check=True)
        hashes={p.relative_to(bundle).as_posix():sha(p) for p in bundle.rglob("*") if p.is_file()}
        (bundle/"SHA256.json").write_text(json.dumps(hashes,indent=2),encoding="utf-8")
        with zipfile.ZipFile(out,"x",zipfile.ZIP_DEFLATED,allowZip64=True) as z:
            for p in bundle.rglob("*"):
                if p.is_file(): z.write(p,p.relative_to(work))
    print(out,sha(out))
    out.with_suffix(out.suffix+".sha256").write_text(sha(out)+"  "+out.name+"\n",encoding="utf-8")
def install(args):
    verify()
    base=P(args.target).expanduser().resolve() if args.target else ROOT.parent/"design-skills-installed"/"skills"
    if base.is_relative_to(ROOT): raise RuntimeError("Install outside verified bundle")
    tasks=[]; names=set()
    for pack in json.loads((ROOT/"catalog.json").read_text(encoding="utf-8")):
        if args.pack and pack["pack"] not in args.pack: continue
        for name in pack["skills"]:
            if name in names or name in (".","..") or P(name).name!=name: raise RuntimeError("Skill name conflict: "+name)
            names.add(name); src=ROOT/"packs"/pack["pack"]/name; dst=base/name
            if dst.exists() or dst.is_symlink(): raise FileExistsError(dst)
            tasks.append((src,dst))
    if not tasks: raise RuntimeError("No matching skills")
    for src,dst in tasks: print(dst)
    if args.dry_run: return
    base.mkdir(parents=True,exist_ok=True); created=[]
    try:
        for src,dst in tasks:
            with tempfile.TemporaryDirectory(dir=base) as td:
                stage=P(td)/"skill"; shutil.copytree(src,stage)
                if dst.exists() or dst.is_symlink(): raise FileExistsError(dst)
                stage.rename(dst); created.append(dst)
    except Exception:
        for dst in reversed(created): shutil.rmtree(dst)
        raise
def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="action",required=True)
    a=sub.add_parser("prepare"); a.add_argument("--output",default="design-skills-offline.zip"); a.add_argument("--ui-skill-dir"); a.add_argument("--ui-cli-version",default="latest"); a.add_argument("--with-runtime",action="store_true")
    sub.add_parser("verify")
    a=sub.add_parser("install"); a.add_argument("--target"); a.add_argument("--pack",choices=PACK_CHOICES,action="append"); a.add_argument("--dry-run",action="store_true")
    args=p.parse_args()
    if args.action=="prepare": prepare(args)
    elif args.action=="verify": verify()
    else: install(args)
if __name__=="__main__": main()
