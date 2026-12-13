"""GPU cel pass and grading for the evaluated Blender animation."""

import numpy as np, moderngl as gl
import os, sys, time, subprocess, cv2
from pathlib import Path
from shotlist import SHOTS
from bisect import bisect_right

src = Path(__file__).resolve().parent
os.chdir(src.parent)
vertices = """#version 330
out vec2 uv;
void main(){
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    uv=vec2(p.x,1.-p.y);
    gl_Position=vec4(p*2.-1.,0.,1.);
}"""


class Render:
    def __init__(self, w=1920, h=1080, file="full"):
        ctx = self.ctx = gl.create_standalone_context(backend="egl")
        print(ctx.info["GL_RENDERER"], w, h, flush=True)
        self.w, self.h = w, h
        self.yuv = ctx.program(
            vertex_shader=vertices, fragment_shader=(src / "nv12.frag").read_text()
        )
        self.yuv["rgb"] = 3
        self.conv = ctx.vertex_array(self.yuv, [])
        self.nvbuffer = ctx.framebuffer([ctx.texture((w // 4, h * 3 // 2), 4)])
        self.shader = g = ctx.program(
            vertex_shader=(src / "scene.vert").read_text(),
            fragment_shader=(src / "scene.frag").read_text(),
        )
        self.pass2 = f = ctx.program(
            vertex_shader=vertices, fragment_shader=(src / "grade.frag").read_text()
        )
        pack = np.load("work/" + file + ".npz")
        self.frames, self.cam, self.lens, self.names = [
            pack[key] for key in ("frames", "poses", "lens", "names")
        ]
        mesh = pack["mesh"]
        mesh = mesh[np.argsort(mesh[:, -1], kind="stable")]
        regions = np.bincount(mesh[:, -1].astype(np.int32))
        self.offsets = np.r_[0, regions.cumsum()]
        self.effects = [
            idx for idx, x in enumerate(self.names) if x.startswith("Fire •")
        ]
        self.quad = ctx.vertex_array(f, [])
        self.geo = ctx.vertex_array(
            g,
            [
                (
                    ctx.buffer(mesh.tobytes()),
                    "3f 3f 4f 1f",
                    "point",
                    "normal",
                    "albedo",
                    "joint",
                )
            ],
        )
        self.color = ctx.texture((w, h), 4)
        self.color.repeat_x = self.color.repeat_y = False
        self.depth = ctx.depth_texture((w, h))
        self.depth.compare_func = ""
        self.frame = ctx.framebuffer([self.color], self.depth)
        self.output = ctx.framebuffer([ctx.texture((w, h), 4)])
        noise = np.random.default_rng(893).integers(
            0, 256, (256, 256, 3), dtype="uint8"
        )
        self.noise = ctx.texture((256, 256), 3, noise.tobytes())
        self.noise.use(2)
        from PIL import Image, ImageDraw, ImageFont

        image = Image.new("L", (1024, 250))
        draught = ImageDraw.Draw(image)
        draught.rectangle((7, 7, 1016, 242), outline=190, width=4)
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 127
        )
        draught.text((510, 117), "Anicrad", font=font, anchor="mm", fill=245)
        self.credit = ctx.texture(image.size, 1, image.tobytes())
        self.credit.use(4)
        f["credit"] = 4
        self.pass2["frame"] = 0
        self.pass2["zbuf"] = 1
        for prog in (g, f):
            if "grain" in prog:
                prog["grain"] = 2
        self.starts = [s[0] for s in SHOTS]
        self.matrices = np.zeros((128, 4, 4), "f")

    def draw(self, i, buffer=None):
        shot = SHOTS[bisect_right(self.starts, i) - 1]
        a, b, env, n = shot
        zone = ["hall", "night", "ruins", "meteor", "lava", "forest"].index(env)
        s = bisect_right(self.frames, i) - 1
        q = min(s + 1, len(self.frames) - 1)
        r = (i - self.frames[s]) / max(1, self.frames[q] - self.frames[s])
        mats = self.cam[s] + np.float32(r) * (self.cam[q] - self.cam[s])
        camera = mats[-1]
        fov = (self.lens[s] + r * (self.lens[q] - self.lens[s])) / 18
        proj = np.array(
            [
                [fov, 0, 0, 0],
                [0, fov * self.w / self.h, 0, 0],
                [0, 0, -1.00016, -0.0700056],
                [0, 0, -1, 0],
            ],
            dtype="f",
        )
        vp = proj @ np.linalg.inv(camera)
        g = self.shader
        f = self.pass2
        hot = (
            1.0
            if env in ("meteor", "lava") or 4162 <= i < 6965
            else 0.54
            if n in ("beam", "cloud", "palms", "explode", "inferno")
            else 0.0
        )
        for prog in (g, f):
            prog["time"] = i / 60
            prog["hot"] = hot
            prog["zone"] = float(zone)
        g["vp"].write(vp.T.copy())
        g["eye"] = tuple(camera[:3, 3])
        self.matrices[: len(mats)] = mats.transpose((0, 2, 1))
        g["bones"].write(self.matrices)
        fire = mats[self.effects]
        lights = np.column_stack(
            (fire[:, :3, 3], np.linalg.norm(fire[:, :3, 0], axis=1))
        )
        g["fires"].write(lights.astype("f"))
        qflash = max(
            [
                0.0,
                1.0 - i / 60,
                *[
                    1.0 - abs(i - k) / d
                    for k, d in [
                        (2393, 5),
                        (2700, 4),
                        (3250, 6),
                        (5168, 6),
                        (6163, 10),
                        (6575, 3),
                        (6668, 4),
                        (10519, 7),
                        (10860, 39),
                        (19026, 44),
                    ]
                ],
            ]
        )
        f["flash"] = qflash
        f["black"] = (
            1.0
            if n in ("silent", "black")
            else 0.99
            if n == "fade"
            else 0.71
            if n == "ember"
            else 0.0
        )
        f["storm"] = (
            0.75
            if hot and n not in ("whisper", "eye", "eyes", "stare", "silent", "last")
            else 0.0
        )
        ctx = self.ctx
        self.frame.use()
        self.frame.clear(0, 0, 0, 0, depth=1)
        ctx.enable(gl.DEPTH_TEST)
        live = (mats[:-1, 2, 3] > -9).astype("i")
        ranges = np.diff(np.r_[0, live, 0])
        for begin, end in zip(np.where(ranges == 1)[0], np.where(ranges == -1)[0]):
            start = self.offsets[begin]
            self.geo.render(vertices=int(self.offsets[end] - start), first=int(start))
        self.color.build_mipmaps(max_level=8)
        self.output.use()
        ctx.disable(gl.DEPTH_TEST)
        self.color.use(0)
        self.depth.use(1)
        self.quad.render(vertices=3)
        if buffer is not None:
            self.nvbuffer.use()
            self.output.color_attachments[0].use(3)
            self.conv.render(vertices=3)
            self.nvbuffer.read_into(buffer, components=4, alignment=1)
            return
        return self.output.read(components=4, alignment=1)

    def array(self, i):
        return cv2.cvtColor(
            np.frombuffer(self.draw(i), np.uint8).reshape(self.h, self.w, 4),
            cv2.COLOR_RGBA2BGR,
        )

    def review(self):
        from analyse import sheet

        cells = []
        for a, b, e, n in SHOTS:
            mid = (a + b) // 2
            pic = self.array(mid)
            cells.append((f"{a}   {n}", pic))
        sheet(cells, "review", 240, 5, 8)

    def benchmark(self, first=16765, count=90):
        self.draw(first)
        start = time.perf_counter()
        for i in range(first, first + count):
            self.draw(i)
        print("fps:", count / (time.perf_counter() - start), flush=True)


if __name__ == "__main__":
    renderer = Render(
        int(sys.argv[1]), int(sys.argv[1]) * 9 // 16, os.getenv("CACHE", "full")
    )
    for arg in sys.argv[2:]:
        if arg == "review":
            renderer.review()
        elif arg == "bench":
            renderer.benchmark()
        else:
            cv2.imwrite(
                "work/test-" + arg + ".jpg",
                renderer.array(int(arg)),
                [cv2.IMWRITE_JPEG_QUALITY, 95],
            )
