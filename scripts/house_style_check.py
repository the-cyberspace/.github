#!/usr/bin/env python3
"""House style check: python3 house_style_check.py <folder-with-clones> [--org <clone of the-cyberspace/.github>]
or in the CI of one repo: python3 house_style_check.py --repo . [--kind A|B]. Lists deviations; exit code 1 if there are any."""
import os, re, sys
A = {"cache-stats-card","ensemble-plume-card","sun-shadow-card","river-level-card","ha-ensemble-plume","home-and-neighbourhood-nl",
     "valhalla-travel-time","monitor-for-cloudflare"}
B = {"open-koppelingen"}
ORDER = ["Installation","What you can do with it","What you get","Configuration","Setup","How the data is updated",
         "Privacy and data use","Data sources and attribution","Known limitations","Troubleshooting","Removal","Languages",
         "Development","Support this project","Trademarks","Contributing","Licence"]
# synonyms that are no longer allowed (always use the canonical name)
SYNONYMS = {"License":"Licence","Credits and license":"Licence","Privacy":"Privacy and data use","Data usage":"Privacy and data use",
            "Data updates and data use":"How the data is updated","How data is updated":"How the data is updated",
            "Data and attribution":"Data sources and attribution","Data and licences":"Data sources and attribution",
            "Licences and attribution":"Data sources and attribution","Data sources and credits":"Data sources and attribution",
            "Demo and development":"Development","Not affiliated":"Trademarks","Translations":"Languages",
            "Nederlands":"### Nederlands under Languages","In het Nederlands":"### Nederlands under Languages",
            "Nederlands (kort)":"### Nederlands under Languages","Screenshots":"'See it in action' at the top",
            "See it in action":"'**See it in action.**' as a paragraph at the top","How it looks in Home Assistant":"'See it in action' at the top",
            "Entities":"What you get","Requirements":"### Requirements under Installation"}
# sentence that belongs in every README (HOUSE_STYLE §2.10); line breaks are allowed in between
IDEAS = re.compile(r"New\s+ideas\s+and\s+extensions\s+are\s+always\s+welcome", re.I)
# shared via the-cyberspace/.github (may also be in the repo itself)
SHARED = [".github/ISSUE_TEMPLATE/bug_report.yml",".github/ISSUE_TEMPLATE/feature_request.yml",".github/ISSUE_TEMPLATE/config.yml",
          ".github/PULL_REQUEST_TEMPLATE.md","CONTRIBUTING.md","SECURITY.md"]
OWN = [".github/dependabot.yml","CHANGELOG.md","LICENSE"]

def heads_of(t):
    out, fence = [], False
    for ln in t.split("\n"):
        if re.match(r"^\s*(```|~~~)", ln): fence = not fence
        elif not fence:
            m = re.match(r"^## (.+?)\s*$", ln)
            if m: out.append(m.group(1))
    return out

def check(p, kind, org=None):
    rd = os.path.join(p, "README.md")
    t = re.sub(r"<!--.*?-->", "", open(rd, encoding="utf-8").read(), flags=re.S); issues = []
    heads = heads_of(t)
    if t.lstrip().startswith("# ") is False: issues.append("README does not start with '# Name'")
    if not IDEAS.search(t): issues.append("README does not say that new ideas and extensions are welcome (§2.10)")
    for h in heads:
        if kind == "A" and h in SYNONYMS: issues.append(f"heading '{h}' → {SYNONYMS[h]}")
    if kind == "A":
        if not re.search(r"<picture>.{0,400}icon", "\n".join(t.splitlines()[:10]), re.S): issues.append("no icon <picture> at the top")
        mp = len(re.findall(r"Marketplace-(available|custom%20repository|pending%20approval|moved%20to%20[A-Za-z0-9%-]+)", t))
        if mp != 1: issues.append(f"{mp} Marketplace badges (must be 1)")
        for need, pat in [("release","github/v/release"),("min HA","label=Home%20Assistant"),("validate","workflow/status/"),
                          ("licence","github/license"),("stars","github/stars"),("downloads","github/downloads"),
                          ("last commit","last-commit"),("issues","github/issues")]:
            if not re.search(pat, t): issues.append(f"badge missing: {need}")
        if "**See it in action.**" not in t: issues.append("no '**See it in action.**'")
        known = [h for h in heads if h in ORDER]
        if known != sorted(known, key=ORDER.index): issues.append("canonical headings in a different order: " + " · ".join(known))
        for need in ("Installation", "Licence"):
            if need not in heads: issues.append(f"no ## {need}")
        for f in SHARED:
            if not os.path.exists(os.path.join(p, f)) and not (org and os.path.exists(os.path.join(org, f))): issues.append("missing " + f)
        for f in OWN:
            if not os.path.exists(os.path.join(p, f)): issues.append("missing " + f)
    else:
        if ":wave:" in t[:400] or "Hi there" in t[:400]: issues.append("starts with 'Hi there! :wave:'")
        if not re.search(r"^\*\*[^*].+\*\*\s*$", t, re.M): issues.append("no bold tagline")
        if "What's inside" not in heads: issues.append("no ## What's inside")
        if os.path.exists(os.path.join(p, "LICENSE")) and "Licence" not in heads: issues.append("LICENSE but no ## Licence")
        if not os.path.exists(os.path.join(p, "LICENSE")) and "Licence" in heads: issues.append("## Licence but no LICENSE")
    return issues

def main(a):
    org = a[a.index("--org") + 1] if "--org" in a else None
    if "--repo" in a:
        p = a[a.index("--repo") + 1]; kind = a[a.index("--kind") + 1] if "--kind" in a else "A"
        targets = [(os.path.basename(os.path.abspath(p)), p, kind)]
    else:
        root = a[0]
        targets = [(r, os.path.join(root, r), "A" if r in A else "B") for r in sorted(os.listdir(root))
                   if (r in A or r in B) and os.path.isfile(os.path.join(root, r, "README.md"))]
    tot = 0
    for r, p, kind in targets:
        issues = check(p, kind, org); tot += len(issues)
        print(f"{r} [{kind}]: {'OK' if not issues else str(len(issues)) + ' deviations'}")
        for i in issues: print("   - " + i)
    print(f"Total: {tot}")
    return 1 if tot else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
