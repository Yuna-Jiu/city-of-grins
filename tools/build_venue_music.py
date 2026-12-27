"""Author the complete coastal programme and indoor songs; retain the show edit.
Use ffmpeg with libvorbis. Master WAVs stay outside the exported game.
"""
from pathlib import Path
import subprocess

root=Path(__file__).resolve().parents[1]
audio=root/'godot/assets/audio'
for i in (2,3,5,6,8,9):
    src=root/f'songs/F{i}.wav'
    dest=audio/('f2_coast.ogg' if i==2 else f'f{i}.ogg')
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-map','0:a:0','-vn',
                    '-map_metadata','-1','-c:a','libvorbis','-q:a','6',str(dest)],check=True)
    print(dest.name,dest.stat().st_size)
