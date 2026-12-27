"""Regenerate the Android typefaces from the OFL files already used on the web."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from shutil import copyfile

root = Path(__file__).resolve().parent
fonts = root.parent / 'fonts'
res = root / 'app/src/main/res/font'
assets = root / 'app/src/main/assets/licenses'
for folder in [res, assets]:
    folder.mkdir(parents=True, exist_ok=True)
for source, name, settings in [
    ('bricolage-grotesque','bricolage',{'opsz':36,'wdth':100,'wght':760}),
    ('dm-sans','dm_sans',{'wght':525}),
    ('dm-sans','dm_bold',{'wght':725}),
]:
    face=TTFont(fonts/(source+'.woff2'),recalcTimestamp=False)
    font=instantiateVariableFont(face,settings,inplace=False)
    font.flavor=None
    font.recalcTimestamp=False
    font['head'].modified=3869856000
    font.save(res/(name+'.ttf'))
    copyfile(fonts/(source+'-OFL.txt'),assets/(source+'-OFL.txt'))
copyfile(root.parent/'LICENSE',assets/'monster-office.txt')
copyfile(root.parent/'3d/vendor/THREE-LICENSE.txt',assets/'three.txt')
