"""Build the high-detail version from the same animation; keep the initial layout distinct."""

from pathlib import Path
import sys, os
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import direct, finish
from shotlist import SHOTS
import hero_actors

sys.modules["actors"] = hero_actors
os.environ["OUTPUT_BLEND"] = "Cinematic.blend"
direct.build()
finish.embellish()
finish.author_preview(direct.scene)
finish.cloth_follow(direct.scene)
direct.scene.name = "01 | Sukuna vs Jogo"
direct.animate(SHOTS)
