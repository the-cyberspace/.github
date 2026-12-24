#!/usr/bin/env python3
"""House style check: python3 house_style_check.py <folder-with-clones> [--org <clone of the-cyberspace/.github>]
or in the CI of one repo: python3 house_style_check.py --repo . [--kind A|B]. Lists deviations; exit code 1 if there are any."""
import glob, os, re, sys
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

# Theme variables (kind A, 24 Dec 2026): cards look like stock Home Assistant and follow a theme only through standard HA
# variables or an own --<card>-* hook, never through private RF tokens. Private tokens fail; a missing fallback or a
# hard-coded colour is a warning (printed, not failing).
PRIVATE = re.compile(r"--rf-[\w-]+|rf-huisstijl|rf-stijl\.js|rfHass\b")
VAR = re.compile(r"var\(\s*(--[\w-]+)\s*(,)?")
HEX = re.compile(r"(?<![\w&])#[0-9a-fA-F]{3,8}\b")
# HA always defines these, so a fallback is optional
CORE = re.compile(r"^--(primary|secondary|disabled)-(text|background)-color$|^--(card-background|divider|primary|accent)-color$"
                  r"|^--ha-(space|font|border-radius|card|section)-|^--mdc-icon-size$|^--state-|^--rgb-")

def card_sources(p):
    pats = ("src/**/*.js", "src/**/*.ts", "*.js")
    out = []
    for pat in pats:
        out += [f for f in glob.glob(os.path.join(p, pat), recursive=True)
                if not re.search(r"node_modules|/dist/|\.min\.|/demo/|/tests?/|rollup|vite|eslint|prettier", f)]
    return sorted(set(out))

def check_theme_vars(p):
    errors, warnings = [], []
    for f in card_sources(p):
        rel = os.path.relpath(f, p)
        for n, line in enumerate(open(f, encoding="utf-8", errors="ignore"), 1):
            s = line.strip()
            if s.startswith(("//", "*", "/*")): continue
            for m in PRIVATE.finditer(line):
                errors.append(f"{rel}:{n}: private RF token '{m.group(0)}' (use an HA theme variable or --<card>-* hook)")
            for m in VAR.finditer(line):
                v, fb = m.group(1), m.group(2)
                if not fb and not CORE.search(v) and not v.startswith("--tc-") and not v.startswith("--" + os.path.basename(os.path.abspath(p)).split("-card")[0]):
                    warnings.append(f"{rel}:{n}: var({v}) without fallback")
            bare = HEX.findall(re.sub(r"var\([^)]*\)|light-dark\([^)]*\)", "", line))
            if bare and "fill=" not in line and "stroke=" not in line:
                warnings.append(f"{rel}:{n}: hard-coded colour {', '.join(bare)} outside var()/light-dark() fallback")
    return errors, warnings


def heads_of(t):
    out, fence = [], False
    for ln in t.split("\n"):
        if re.match(r"^\s*(```|~~~)", ln): fence = not fence
        elif not fence:
            m = re.match(r"^## (.+?)\s*$", ln)
            if m: out.append(m.group(1))
    return out

WARNINGS = []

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
        e, w = check_theme_vars(p); issues += e; WARNINGS.extend(w)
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
        for w in WARNINGS[:10]: print("   ~ warning: " + w)
        if len(WARNINGS) > 10: print(f"   ~ ... {len(WARNINGS) - 10} more warnings")
        WARNINGS.clear()
    print(f"Total: {tot}")
    return 1 if tot else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
