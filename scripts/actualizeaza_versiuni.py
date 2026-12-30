"""Citește ultima versiune (release, inclusiv pre-release) a fiecărui proiect din ghid și scrie versiuni.json.

Rulează zilnic din GitHub Actions. Fără dependențe: doar biblioteca standard Python.
Dacă s-a schimbat ceva față de versiuni.json, scrie lista schimbărilor în schimbari.md (pentru issue-ul de notificare).
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

REPOS = [
    "costyn33l/MST2-Delphi-CP-AA-Maps-Waze-on-VC",
    "tetesh/mst2-delphi-mod",
    "nfs070591-bit/mib2-delphi-wireless-aa",
    "Matze89x/mst2d-carplay-aid",
    "Unzensiert/mib2-delphi-carplay-cluster",
    "tehfalcon-vw/mst2-nar-carplay-maps",
    "Hayumss/VW-Polo-Android-Auto-Navigation-Cluster-Virtual-Cockpit",
    "orzech1994/mib2-delphi-airplay",
    "olli991/mib-std2-pq-zr-toolbox",
    "kkrvch/mib-std2-wirelessbridge",
    "perkthefox/mst2-cluster-nav",
    "webbug-dev/mst2-cluster-nav-android-auto",
    "xPaiiN/mst2-carplay-vc",
    "kkrvch/mib-std2-kombibridge",
    "MrGame11/mib-std2-AAtoKombi",
    "tehfalcon-vw/MIB2-PQ-Patches",
    "TsvetomirGT/mst2-carplay-navigation-mfd",
    "Adamantyn/mib2-std-bt-cover-art",
    "1mikew/mst2-altscreen-carplay",
    "mrfixpl/mib-std2-skins-customization",
    "mib2h/mib2h-cluster-map",
    "mib2h/mib2h-wireless",
    "chrzanowy/mhi2-wireless-carplay",
    "chrzanowy/mhi2-aid-carplay",
    "omonob/VW-MHI2-Wireless-Carplay-Maps",
    "AMDFX60/mib-cluster-map",
    "mib2h/mib2h-android-auto-vc",
    "harman-f/MHI2_navignore",
    "harman-f/mhi2_altscreen_carplay",
    "Mr-MIBonk/M.I.B._More-Incredible-Bash",
    "jilleb/mib2-toolbox",
    "OneB1t/VcMOSTRenderMqb",
    "congobg/Audi_WiFi_SmartPhone_AltScreen",
    "chefranov/mhi2-au37x-carplay",
    "top11r/mhi2-aug22-carplay",
    "ProManiFest2122/mhi2-k3346-carplay-vc",
    "emotional-lau/Audi-MHI2-Wireless-CarPlay",
    "Tristar10/audi-tt-8s-altscreen",
    "ekuka86/audi-mhi2-carplay-hud",
    "MacRayItSolutions/startray",
    "luka-dev/mib2q-carplay-rgi",
    "kamgurgul/mib2q-carplay",
    "daszyp/MIBFlow-MHI2Q-CarPlay-AndroidAuto-VirtualCockpit",
    "corashina/mibsi-cluster-bridge",
    "yuedizhibo/MHI2Q-CarPlay-AltScreen",
    "Lanye-z/MHI2Q-CarPlay-MMI-Mirror",
    "wrngwrld/mmi-car-customizer",
    "n3oka/MOI3-LG-VW-HMI-enhancements",
    "bolo9823/MIB3-LG-Toolbox",
    "aslaniar/mib3-carplay-cluster",
    "blc1996/mib3-carplay-cluster",
    "lipedesign/mib3-moi3-altscreen",
    "fifthBro/mh2p-cluster",
    "LawPaul/MH2p_SD_ModKit",
    "LawPaul/MH2p_CarPlay_FullScreen",
    "audijiJQ/AUDI_MH2P_Altscreen_Carplay-maps",
    "omonob/Audi-MH2P-CarPlay-Maps",
    "jilleb/lg-moi3-hmi-plus",
    "lonsdaleite/lg-moi3-fixes",
    "edzenis/mib2high-carplay-altscreen-rgi",
    "tfourj/MIB2-Patcher",
    "rkasinsky/audi-MIBDash",
    "Gadzhovski/mib1-high-carplay-androidauto",
    "jilleb/mib1-toolbox",
    "rtammekivi/mmi3g-endgame",
    "Albatoruz/MMI-3G-Plus-reloaded",
    "Ervins29/mmi3gp-carplay",
    "50bvd/mmi3g-green-menu-activator",
    "dniHze/desay-rcd330-android-auto",
    "mofman/vw-rcd330-desay-b-version-air",
    "DinTonic/rcd330-noname-redux",
    "ergosteur/rcd330-noname-mods",
    "CorsairCat/mhi2-pcm4-carplay-alt-cluster",
    "a78c7/touareg-cn-carplay-mods",
    "congobg/MST2_EU_AU_P0962D_CP_AA_BG",
    "korni92/RNS-E-Hudiy",
    "noobychris/audi-can-rpi",
    "jroark/rnse-sdbridge",
]

# Doar urmărite: NU apar în ghid, dar o schimbare la ele deschide tot un issue de notificare.
WATCH = {
    "dronchik123124/VAG-Flash": "unealtă din secțiunea 7",
    "zakklmv/wireless-carplay-altscreen-dongles": "adaptoare, secțiunea 6",
    "mib2h/mib2h-settings": "pagină de setări, în test",
    "jiangbo2571/MST2-CarPlay-Maps": "Technisat China P0478T, versiune de test",
    "vag-mib/MHI2-C7PA_1006_2-Carplay-Maps": "Audi A6L China",
    "binarybase/mhi2-touchpad-fix": "touchpad A7, P3634",
}

TOKEN = os.environ.get("GITHUB_TOKEN", "")
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "ghid-vag-versiuni"})
    if TOKEN:
        req.add_header("Authorization", "Bearer " + TOKEN)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def info(repo, commits=False):
    try:
        rel = [] if commits else get(f"https://api.github.com/repos/{repo}/releases?per_page=5")
        rel = [r for r in rel if not r.get("draft")]
        if rel:
            r = rel[0]
            return {"tag": r.get("tag_name") or "", "name": (r.get("name") or "").strip(), "date": (r.get("published_at") or "")[:10],
                    "pre": bool(r.get("prerelease")), "url": r.get("html_url") or f"https://github.com/{repo}/releases"}
        c = get(f"https://api.github.com/repos/{repo}/commits?per_page=1")
        if c:
            return {"tag": "", "name": "", "date": c[0]["commit"]["committer"]["date"][:10], "pre": False,
                    "url": f"https://github.com/{repo}/commits"}
    except Exception as e:  # un proiect indisponibil nu oprește restul
        print(f"{repo}: {e}", file=sys.stderr)
    return None


def main():
    path = "versiuni.json"
    old = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            old = json.load(f).get("proiecte", {})
    new = {}
    for repo in REPOS + list(WATCH):
        i = info(repo, commits=repo in WATCH)  # la cele urmărite: ultimul commit (ex. publicarea sursei)
        new[repo] = i if i else old.get(repo)
    changes = []
    for repo, i in new.items():
        o = old.get(repo)
        if i and o and (i.get("tag"), i.get("date")) != (o.get("tag"), o.get("date")):
            note = f" — _doar urmărit, nu e în ghid: {WATCH[repo]}_" if repo in WATCH else ""
            changes.append(f"- **{repo}**: {o.get('tag') or o.get('date')} → **{i.get('tag') or i.get('date')}** ({i.get('date')}) {i.get('url')}{note}")
    if new == old:
        print("Nicio schimbare.")
        return
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"verificat": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "proiecte": new}, f, ensure_ascii=False, indent=1)
        f.write("\n")
    if changes:
        with open("schimbari.md", "w", encoding="utf-8") as f:
            f.write("Versiuni noi la proiectele din ghid. Verifică dacă textul de compatibilitate din ghid mai e corect:\n\n")
            f.write("\n".join(changes) + "\n")
    print(f"{len(changes)} schimbări.")


if __name__ == "__main__":
    main()
