"""Render the RealmCheck demo video from the REAL Onyx testnet run.

Frames are plain terminal-style cards (PIL) stitched with ffmpeg.
All hashes/addresses/heights are the verified real values from the
testnet run on 2026-12-01. No real money anywhere: Onyx testnet only.
"""
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "demo-frames")
os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
BG = (13, 17, 23)
FG = (230, 237, 243)
GREEN = (63, 185, 80)
BLUE = (88, 166, 255)
YELLOW = (210, 153, 34)
GREY = (139, 148, 158)

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 22)
    BIG = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 34)
    SMALL = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 18)
except Exception:
    FONT = BIG = SMALL = ImageFont.load_default()


def frame(name, title, lines, accent=GREEN):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 64], fill=(22, 27, 34))
    d.text((40, 16), title, font=BIG, fill=accent)
    y = 100
    for text, color, font in lines:
        for chunk in text.split("\n"):
            d.text((40, y), chunk, font=font or FONT, fill=color)
            y += 30
        y += 8
    img.save(os.path.join(OUT, name))
    return name


def main():
    scenes = []
    scenes.append(frame("01-title.png", "RealmCheck", [
        ("Audit any Gno.land realm, publish the report on-chain", BLUE, BIG),
        ("", FG, FONT),
        ("Gnome Tavern Hackathon 2026 — Gno.land Onyx testnet", FG, FONT),
        ("", FG, FONT),
        ("Most realms are unaudited black boxes.", FG, FONT),
        ("RealmCheck scores a realm on 7 automated checks", FG, FONT),
        ("and writes the report to a public on-chain registry.", FG, FONT),
        ("", FG, FONT),
        ("Testnet only. No real money. No card.", GREEN, FONT),
    ]))
    scenes.append(frame("02-checks.png", "1  The 7 checks", [
        ("page_ok            realm page loads", FG, FONT),
        ("render_nonempty    Render output is shown", FG, FONT),
        ("has_source         $download lists .gno files", FG, FONT),
        ("has_tests          a _test.gno file exists", FG, FONT),
        ("has_crossing_funcs at least one func X(... realm)", FG, FONT),
        ("has_render         source defines func Render(", FG, FONT),
        ("no_banned_imports  no os / net/http / syscall", FG, FONT),
        ("", FG, FONT),
        ("score = 100 x passed / total", YELLOW, FONT),
    ]))
    scenes.append(frame("03-audit.png", "2  Auditing the counter realm", [
        ("$ python3 auditor/audit.py \\", YELLOW, FONT),
        ("    gno.land/r/g17l82yg3lddxgaufnls053wv8qdhs54cxwr5zzr/counter", YELLOW, FONT),
        ("", FG, FONT),
        ("score: 100", GREEN, BIG),
        ("passed: page_ok, render_nonempty, has_source, has_tests,", FG, FONT),
        ("        has_crossing_funcs, has_render, no_banned_imports", FG, FONT),
        ("failed: []", FG, FONT),
        ("", FG, FONT),
        ("files: counter.gno, counter_test.gno, gnomod.toml", GREY, FONT),
    ]))
    scenes.append(frame("04-deploy.png", "3  Registry realm on Onyx testnet", [
        ("$ gnokey maketx addpkg -pkgpath \\", YELLOW, FONT),
        ("    gno.land/r/g17l...5zzr/realmcheck ...", YELLOW, FONT),
        ("", FG, FONT),
        ("OK!  GAS USED: 6904241  HEIGHT: 1534906", GREEN, FONT),
        ("TX HASH:", FG, FONT),
        ("HSJetIxuUDQ2gLEBq9wu129qMy7D58DLzXnFjEGhR+E=", BLUE, SMALL),
        ("", FG, FONT),
        ("Live at latest.testnets.gno.land/r/g17l.../realmcheck", FG, FONT),
    ]))
    scenes.append(frame("05-submit.png", "4  Publishing the report on-chain", [
        ("$ python3 auditor/audit.py <counter> --submit", YELLOW, FONT),
        ("", FG, FONT),
        ("SubmitReport(...) -> (0 int)", GREEN, FONT),
        ("OK!  GAS USED: 1962694  HEIGHT: 1534923", GREEN, FONT),
        ("TX HASH:", FG, FONT),
        ("jLsfUvVB7Uxw9NiBEYqNl4RM36dH8pl+y6VEPv3yjY8=", BLUE, SMALL),
        ("", FG, FONT),
        ("Auditor address comes from the live frame — no spoofing.", FG, FONT),
    ]))
    scenes.append(frame("06-verify.png", "5  Anyone can verify it", [
        ("Registry page now shows:", FG, FONT),
        ("", FG, FONT),
        ("Total reports: 1", GREEN, BIG),
        ("Report #0 target=.../counter score=100", FG, FONT),
        ("auditor=g17l82yg3lddxgaufnls053wv8qdhs54cxwr5zzr", FG, FONT),
        ("passed=[page_ok, render_nonempty, has_source, ...]", FG, FONT),
        ("", FG, FONT),
        ("Self-audit of realmcheck itself: also 100.", FG, FONT),
        ("A realm that does not exist: 0. The score discriminates.", YELLOW, FONT),
    ]))
    scenes.append(frame("07-tests.png", "6  Tests pass locally", [
        ("$ cd realm && gno test ./...", YELLOW, FONT),
        ("ok      .   2.06s", GREEN, FONT),
        ("", FG, FONT),
        ("$ gno fmt ./... && gno lint ./...", YELLOW, FONT),
        ("clean", GREEN, FONT),
        ("", FG, FONT),
        ("Realm tests cover SubmitReport, validation,", FG, FONT),
        ("ReportString bounds, and Render output.", FG, FONT),
    ]))
    scenes.append(frame("08-end.png", "RealmCheck — links", [
        ("Registry (Onyx testnet):", FG, FONT),
        ("latest.testnets.gno.land/r/g17l82yg3lddxgaufnls053wv8qdhs54cxwr5zzr/realmcheck", BLUE, SMALL),
        ("", FG, FONT),
        ("Repo:", FG, FONT),
        ("github.com/jxxj-coding/realmcheck", BLUE, SMALL),
        ("", FG, FONT),
        ("Run it: python3 auditor/audit.py gno.land/r/<addr>/<name>", FG, FONT),
        ("Submit: add --submit (testnet GNOT from the faucet)", FG, FONT),
    ], accent=BLUE))
    concat = os.path.join(OUT, "concat.txt")
    with open(concat, "w") as f:
        for s in scenes:
            f.write(f"file '{s}'\nduration 8\n")
        f.write(f"file '{scenes[-1]}'\n")
    video = os.path.join(ROOT, "realmcheck-demo.mp4")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat,
                    "-vf", "scale=1280:720,format=yuv420p", "-r", "30",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", video],
                   check=True, capture_output=True, text=True)
    print("Wrote", video, os.path.getsize(video), "bytes")


if __name__ == "__main__":
    main()
