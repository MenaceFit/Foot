"""Builds the Premiere Pro panel bundle (CEP): one full panel + one small panel per tool.

Usage: python build.py OUT_DIR      -> OUT_DIR/com.styleiphone + installers (needs tools/text3d/dist/t3d.js and ffmpeg)
"""
import base64, io, json, os, shutil, subprocess, sys
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, "..", "..")
out = sys.argv[1]; ext = os.path.join(out, "com.styleiphone")
shutil.rmtree(ext, ignore_errors=True)
for d in ("CSXS", "lib", "polices", "sons", "fonds", "banque"):
    os.makedirs(os.path.join(ext, d))
A = lambda *p: os.path.join(root, "assets", *p)
esb = os.path.join(root, "tools", "text3d", "node_modules", ".bin", "esbuild")
T = "--target=chrome88"   # oldest Chromium inside the supported Premiere versions
for src, dst in ((os.path.join(here, "draw.js"), "draw.js"), (os.path.join(here, "more.js"), "more.js"), (os.path.join(here, "gl.js"), "gl.js"), (os.path.join(here, "emoji.js"), "emoji.js"), (os.path.join(here, "panel.js"), "panel.js"), (os.path.join(here, "text.js"), "text.js"), (os.path.join(here, "audio.js"), "audio.js"), (os.path.join(root, "tools", "text3d", "dist", "t3d.js"), "lib/t3d.js")):
    subprocess.run([esb, src, T, "--charset=utf8", "--log-level=warning", "--outfile=" + os.path.join(ext, dst)], check=True)
shutil.copy(os.path.join(here, "panel.html"), os.path.join(ext, "index.html"))
js = open(os.path.join(here, "host.jsx"), encoding="utf-8").read()   # ASCII only: Adobe's engine may read the file in the system code page
open(os.path.join(ext, "host.jsx"), "w", encoding="ascii", newline="\n").write("".join(ch if ord(ch) < 128 else "\\u%04x" % ord(ch) for ch in js))
b = io.BytesIO(); Image.open(A("character", "mascot_bust.png")).save(b, "WEBP", quality=93, method=6)
pre = json.load(open(os.path.join(root, "tools", "text3d", "presets", "keywords_iphone.json"), encoding="utf-8"))
open(os.path.join(ext, "lib", "presets.js"), "w", encoding="utf-8").write(
    "const PRESETS=" + json.dumps(pre, ensure_ascii=False) + ";\nconst BODY='data:image/webp;base64," + base64.b64encode(b.getvalue()).decode() + "';\n")
for f in ("FredokaOne-Regular.ttf", "Montserrat-ExtraBold.ttf", "Montserrat-Black.ttf", "Anton-Regular.ttf", "Fredoka-SemiBold.ttf"):
    shutil.copy(A("fonts", f), os.path.join(ext, "polices"))
for f in ("bg_bleu.mp4", "bg_vert.mp4"):
    shutil.copy(A("backgrounds", f), os.path.join(ext, "fonds"))
DB = dict(whoosh=-10, pop=-8, ding=-9, cash=-8, sparkle=-10, impact=-8, glitch=-12, riser=-12, click=-24)   # levels of the reference mix
for n, db in DB.items():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", A("sfx", n + ".wav"), "-t", "1.4", "-af", f"volume={db}dB", "-ar", "48000", "-ac", "2", os.path.join(ext, "sons", n + ".wav")], check=True)
# private bank (never in git): BANK/sfx.json {id: [label, seconds, group, ends on playhead, null, second of the loudest moment]} + sfx/*.wav, assets.json {id: [label, kind]} + assets/*.png
bank = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, "out", "banque")
B = {k: json.load(open(os.path.join(bank, k + ".json"), encoding="utf-8")) if os.path.exists(os.path.join(bank, k + ".json")) else {} for k in ("sfx", "assets", "emojis")}
for i in B["sfx"]:
    shutil.copy(os.path.join(bank, "sfx", i + ".wav"), os.path.join(ext, "sons"))
for i in B["assets"]:
    shutil.copy(os.path.join(bank, "assets", i + ".png"), os.path.join(ext, "banque"))
if B["emojis"]:   # emojis.json {id: {nom, g, n: row of the sheet, len, idx, fps, son}} + emojis/ID.bin + emojis/planche.png
    shutil.copytree(os.path.join(bank, "emojis"), os.path.join(ext, "banque", "emojis"))
open(os.path.join(ext, "lib", "bank.js"), "w", encoding="utf-8").write("const BANK=" + json.dumps({**B, "dir": "banque/"}, ensure_ascii=False) + ";\n")
P = [("studio", "Style iPhone (tout)"), ("auto", "Style iPhone - Montage auto"), ("plans", "Style iPhone - Plans"), ("voix", "Style iPhone - Voix"), ("fiches", "Style iPhone - Fiches"), ("controle", "Style iPhone - Contrôle"), ("bandeau", "Style iPhone - Bandeau"), ("chaine", "Style iPhone - Enchaînement"), ("transitions", "Style iPhone - Transitions"), ("mouvements", "Style iPhone - Mouvements"), ("effets", "Style iPhone - Effets"), ("flou", "Style iPhone - Flou et pixels"), ("miroir", "Style iPhone - Miroir"), ("emojis", "Style iPhone - Emojis"), ("assets", "Style iPhone - Assets"), ("textes", "Style iPhone - Textes 3D"),
     ("personnage", "Style iPhone - Personnage"), ("soustitres", "Style iPhone - Sous-titres"), ("fonds", "Style iPhone - Fonds"), ("sons", "Style iPhone - SFX")]
params = "".join(f"<Parameter>{p}</Parameter>" for p in ("--enable-nodejs", "--mixed-context", "--allow-file-access", "--allow-file-access-from-files"))
open(os.path.join(ext, "CSXS", "manifest.xml"), "w", encoding="utf-8").write(f"""<?xml version="1.0" encoding="UTF-8"?>
<ExtensionManifest Version="7.0" ExtensionBundleId="com.styleiphone" ExtensionBundleVersion="3.7.0" ExtensionBundleName="Style iPhone" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<ExtensionList>{"".join(f'<Extension Id="com.styleiphone.{i}" Version="3.7.0"/>' for i, _ in P)}</ExtensionList>
<ExecutionEnvironment><HostList><Host Name="PPRO" Version="[15.4,99.9]"/></HostList><LocaleList><Locale Code="All"/></LocaleList>
<RequiredRuntimeList><RequiredRuntime Name="CSXS" Version="11.0"/></RequiredRuntimeList></ExecutionEnvironment>
<DispatchInfoList>{"".join(f'''
<Extension Id="com.styleiphone.{i}"><DispatchInfo><Resources><MainPath>./index.html</MainPath><ScriptPath>./host.jsx</ScriptPath><CEFCommandLine>{params}</CEFCommandLine></Resources>
<Lifecycle><AutoVisible>true</AutoVisible></Lifecycle><UI><Type>Panel</Type><Menu>{n}</Menu><Geometry><Size><Height>620</Height><Width>430</Width></Size><MinSize><Height>300</Height><Width>240</Width></MinSize></Geometry></UI></DispatchInfo></Extension>''' for i, n in P)}
</DispatchInfoList></ExtensionManifest>
""")
V = range(11, 17)
open(os.path.join(out, "INSTALLER_WINDOWS.bat"), "w", newline="\r\n").write("""@echo off
cd /d "%~dp0"
if not exist "com.styleiphone\\index.html" (
  echo Decompresse d'abord le zip : clic droit, Extraire tout. Puis relance ce fichier.
  pause
  exit /b 1
)
set "D=%APPDATA%\\Adobe\\CEP\\extensions\\com.styleiphone"
xcopy /E /I /Y /Q "com.styleiphone" "%D%" >nul
if errorlevel 1 (
  echo La copie a echoue. Ferme Premiere Pro et recommence.
  pause
  exit /b 1
)
""" + "".join(f'reg add "HKCU\\Software\\Adobe\\CSXS.{v}" /v PlayerDebugMode /t REG_SZ /d 1 /f >nul\n' for v in V) + """echo.
echo C'est installe. Redemarre Premiere Pro, puis menu Fenetre, Extensions, Style iPhone.
pause
""")
open(os.path.join(out, "LISEZ_MOI.txt"), "w", encoding="utf-8-sig", newline="\r\n").write("""PLUGINS STYLE IPHONE POUR PREMIERE PRO (version 15.4 de 2021, ou plus récente)

INSTALLER
1. Décompresse le zip en entier.
2. Ferme Premiere Pro.
3. Windows : double-clique sur INSTALLER_WINDOWS.bat
   Mac : ouvre Terminal, tape  bash  puis un espace, glisse INSTALLER_MAC.command dans la fenêtre, Entrée.
4. Ouvre Premiere : menu Fenêtre, Extensions, Style iPhone (tout). Chaque outil a aussi son petit panneau.

L'installation active le mode développeur des panneaux Adobe : ces plugins ne sont pas signés par Adobe.
Ce mode autorise aussi les autres panneaux non signés : n'installe que ceux en qui tu as confiance.

LE PLUS RAPIDE
1. Pose ta voix, puis sélectionne tes rushes dans le panneau Projet (ou coupe toi-même tes plans).
2. Onglet Voix : colle ta clé ElevenLabs (une seule fois).
3. Onglet Sous-titres : choisis ton style.
4. Onglet Montage auto : Monter ma vidéo.
5. Onglet Contrôle : Vérifier ma vidéo, avant d'exporter.
Première fois : Contrôle, Tester mon Premiere. Le résultat dit si tout est accepté par ta version.
La transcription envoie ta voix à ElevenLabs et consomme des crédits. Chaque fichier n'est transcrit qu'une fois.

AVANT DE COMMENCER
- Enregistre ton projet : les images créées vont dans un dossier Style iPhone à côté. Ne le supprime pas.
- Séquence en 1080x1920, 30 images par seconde.
- Fais ton montage d'abord, les sous-titres en dernier.

UTILISER
- Transitions : sélectionne un ou plusieurs clips, choisis, Poser. Elles se posent à cheval sur la coupe.
- Effets, mots 3D, fiches : clique sur la vidéo ou l'image dans la timeline, puis Poser. La ligne verte Cible, en bas du panneau, dit où ça ira.
- Si tu déplaces ensuite un clip, supprime la transition et repose-la : c'est une image du montage à ce moment-là.
- Enchaînement : ajoute tes PNG détourés dans l'ordre, choisis la façon, Poser. C'est l'effet des iPhone qui s'ouvrent l'un sur l'autre.
- Assets : flèches, rayons, icônes. Pour des rayons derrière un objet, clique d'abord sur l'objet dans la timeline.
- Emojis : 44 emojis animés. Clique sur l'emoji, clique dans l'aperçu pour l'endroit, Poser. Façon : un seul, en pluie, ou qui montent comme en live. Tu peux ajouter tes GIF, WebP ou PNG animés.
- SFX : clique pour écouter, Poser. Tes sons et images ajoutés sont gardés dans Documents, Style iPhone, Ma banque.
- Flou et pixels : clique sur ta vidéo, choisis Flou ou Pixels, puis quand (tout le clip, caché puis révélé, coup rapide...).
- Miroir : un bouton retourne les clips sélectionnés, un 2e clic les remet à l'endroit. Le cadrage suit, et toutes les pistes sont prises avec Tous les plans.
- Transitions impressionnantes : elles lisent ta vidéo image par image, compte quelques secondes. Décoche « La vidéo continue de bouger » pour aller plus vite.
- Créer un son : décris-le en une phrase dans l'onglet SFX (ta clé ElevenLabs, quelques crédits).
- Mouvements : zooms, secousses et entrées, avec de vraies images clés que tu peux modifier.
- Annuler : Ctrl+Z (Cmd+Z), plusieurs fois, car chaque pose compte pour plusieurs actions.

DÉSINSTALLER
Supprime le dossier com.styleiphone :
Windows : %APPDATA%\\Adobe\\CEP\\extensions     Mac : Bibliothèque/Application Support/Adobe/CEP/extensions
""")
sh = os.path.join(out, "INSTALLER_MAC.command")
open(sh, "w", newline="\n").write("""#!/bin/bash
cd "$(dirname "$0")" || exit 1
D="$HOME/Library/Application Support/Adobe/CEP/extensions"
mkdir -p "$D" && cp -R com.styleiphone "$D/" || { echo "La copie a échoué."; exit 1; }
for v in """ + " ".join(map(str, V)) + """; do defaults write com.adobe.CSXS.$v PlayerDebugMode 1; done
killall cfprefsd 2>/dev/null
echo "C'est installé. Redémarre Premiere Pro, puis menu Fenêtre, Extensions, Style iPhone."
""")
os.chmod(sh, 0o755)
print(ext, sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(ext) for f in fs) // 1024, "KB")
