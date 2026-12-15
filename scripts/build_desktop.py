"""Run from a Windows environment with requirements-desktop.txt installed."""
from pathlib import Path
import os
from PIL import Image, ImageDraw
from PyInstaller.__main__ import run

os.chdir(Path(__file__).resolve().parents[1])
Path('build').mkdir(exist_ok=True)
icon = Image.new('RGBA', (512, 512))
draw = ImageDraw.Draw(icon)
draw.rounded_rectangle((0, 0, 511, 511), 135, fill='#2173fa')
draw.polygon([(122, 82), (289, 82), (391, 184), (391, 426), (122, 426)], fill='white')
draw.polygon([(289, 82), (289, 184), (391, 184)], fill='#badcff')
draw.line([(174, 271), (234, 333), (338, 217)], fill='#2173fa', width=40, joint='curve')
icon.save('build/ManuReady.ico', sizes=[(i, i) for i in (16, 24, 32, 48, 64, 128, 256)])
version = Path('VERSION').read_text('utf8').strip()
numbers = tuple(int(part) for part in version.split('.')) + (0,)
version_file = Path('build/version_info.txt').resolve()
version_file.write_text(f"""VSVersionInfo(
  ffi=FixedFileInfo(filevers={numbers}, prodvers={numbers}, mask=0x3f, flags=0,
                    OS=0x40004, fileType=1, subtype=0, date=(0,0)),
  kids=[StringFileInfo([StringTable('040904B0', [
    StringStruct('FileDescription', 'ManuReady'),
    StringStruct('FileVersion', '{version}'),
    StringStruct('ProductName', 'ManuReady'),
    StringStruct('ProductVersion', '{version}'),
    StringStruct('OriginalFilename', 'ManuReady.exe')])]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])])""", encoding='utf8')
assets = ['manuready/' + name for name in ('index.html','style.css','app.js','ui.js','tools.js','workspace.js','studio.js','studio.css')]
if Path('manuready/scie.json.gz').exists():
    assets.append('manuready/scie.json.gz')
assets.extend(['examples/current', 'examples/previous', 'examples/journal.json'])
args = ['--noconfirm', '--onefile', '--windowed', '--name', 'ManuReady', '--icon', str(Path('build/ManuReady.ico').resolve()),
        '--specpath', 'build', '--version-file', str(version_file), '--log-level', 'WARN', '--noupx']
for asset in assets:
    path = Path(asset)
    args.extend(['--add-data', f'{path.resolve()};{path if path.is_dir() else path.parent}'])
if Path('build/vendor').is_dir():
    args.extend(['--paths',str(Path('build/vendor').resolve())])
run(args + [str(Path('desktop.py').resolve())])
