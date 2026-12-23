# Build the chief-builder explainers site: static pages, one folder per project.
# Usage: python3 build.py   (run from this folder; needs ffmpeg and ffprobe)
# It copies each video here, takes a still for its poster, and writes the pages from the
# transcripts. This folder is what gets published with GitHub Pages; build.py is its only source.
import html, shutil, subprocess
from pathlib import Path

# The GoatCounter site code, as in https://CODE.goatcounter.com. Empty means nothing is counted.
GOATCOUNTER = "chief-builder"

HERE = Path(__file__).parent

# One entry per project. Each video: (page name, video file, transcript file, title, who it is for, what it shows)
PROJECTS = [
    {
        "slug": "secure-claude-code",
        "name": "Secure Claude Code – MCP & LLM Gateway",
        "summary": "A lab that puts Claude Code behind a model gateway and a tool gateway, with tokens "
                   "that are useless to a thief. These videos explain how it works, what it stops and where it ends.",
        "repo": "https://github.com/chief-builder/secure-claude-code-mcp-llm-gateway",
        "release": "0.19.0",
        "videos": HERE / "../secure-claude-gateway/video/out",
        "transcripts": HERE / "../secure-claude-gateway/transcripts",
        "groups": [
            ("Start here", [
                ("the-whole-lab", "the-whole-lab", "secure-claude-code-the-whole-lab", "The whole lab in one picture",
                 "Anyone starting out", "Every part of the lab, where each runs, how a sign-in, a model request and a tool call travel between them, and who holds which secret."),
                ("the-idea-in-three-minutes", "five-minutes", "secure-claude-code-explainer", "The idea in three minutes",
                 "Anyone", "A thief copies a token. What stops the thief, and where the protection ends, in plain language."),
                ("an-overview", "secure-claude-gateway-my-voice", "secure-claude-code-overview", "An overview",
                 "People new to the subject", "The three ideas behind the lab."),
                ("watch-it-run", "watch-it-run", "secure-claude-code-watch-it-run", "Watch it run",
                 "Anyone who wants to see the real thing", "A recorded run of the lab, narrated over its screenshots."),
                ("two-people-one-gate", "two-people-one-gate", "secure-claude-code-two-people-one-gate", "Two people, one gate",
                 "Anyone", "Two users reach the same gate, and each gets only their own tools."),
            ]),
            ("How it works", [
                ("for-architects", "secure-claude-gateway-architects-my-voice", "secure-claude-code-for-architects", "For architects",
                 "Technologists and security architects", "The token exchange, the proof on every request, key custody, and what a thief would need."),
                ("keys-in-hardware", "keys-in-hardware", "secure-claude-code-keys-in-hardware", "Keys held in hardware: Mac and Windows",
                 "Technologists and security architects", "How the session key is kept in a Mac's Secure Enclave or a Windows laptop's TPM, what the signing helper will sign, and what hardware does not give you."),
                ("a-tool-server-the-lab-did-not-write", "a-tool-server-the-lab-did-not-write", "secure-claude-code-a-tool-server-the-lab-did-not-write", "A tool server the lab did not write",
                 "Architects and security reviewers", "How the MCP gateway stands in front of GitHub's tool server: who holds which secret, one list from two servers, which GitHub token a call uses, and what leaves the lab."),
                ("when-something-goes-wrong", "when-something-goes-wrong", "secure-claude-code-when-something-goes-wrong", "When something goes wrong",
                 "Operators and architects", "How a refusal or a breakdown is reported: a vague reply, an exact log, what each status means, and how to find the reason."),
            ]),
            ("Security and risk", [
                ("who-could-attack-this", "who-could-attack-this", "secure-claude-code-who-could-attack-this", "Who could attack this, and what stops them",
                 "Security reviewers and risk managers", "The threat model, one attacker at a time: what each of eight attackers tries, what stops them, and what the lab does not stop."),
                ("how-do-you-know-it-works", "how-do-you-know", "secure-claude-code-how-do-you-know", "How do you know it works?",
                 "Technologists and risk managers", "How the lab tests its own checks, what that found, and what a pass does not prove."),
                ("for-product-and-risk-managers", "secure-claude-gateway-product-risk-my-voice", "secure-claude-code-for-product-and-risk", "For product and risk managers",
                 "Product and risk managers", "The controls, the evidence, the risk that remains, and the status."),
            ]),
            ("Running it for real", [
                ("todays-claude-code", "todays-claude-code", "secure-claude-code-todays-claude-code", "Does it still work with today's Claude Code?",
                 "Engineers and operators", "The daily check that tries the newest Claude Code against the lab, how the check was itself tested, and what a green run does not tell you."),
                ("from-lab-to-deployment", "from-lab-to-deployment", "secure-claude-code-from-lab-to-deployment", "From lab to deployment",
                 "Architects, and product and risk leads", "Five rules to keep, the parts to replace, how to reach every laptop, and what the lab does not answer. Advice, not a tested procedure."),
            ]),
        ],
    },
]

MARK = '<svg class="mark" viewBox="0 0 5 4" shape-rendering="crispEdges" aria-hidden="true">' + "".join(
    f'<rect x="{x}" y="{y}" width="1.02" height="1.02"/>'
    for x, y in [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1),
                 (0, 2), (1, 2), (3, 2), (4, 2), (0, 3), (4, 3)]) + "</svg>"

e = html.escape


def page(root, title, body):  # root is the path back to the top of the site, such as "../"
    counter = (f'<script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>\n'
               if GOATCOUNTER else "")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<link rel="stylesheet" href="{root}style.css">
</head>
<body>
<header><a class="brand" href="{root}">{MARK}<span>chief-builder</span></a><span class="tagline">Evidence over opinion.</span></header>
<main>
{body}
</main>
<footer><a href="https://github.com/chief-builder">github.com/chief-builder</a></footer>
{counter}<script src="{root}play.js"></script>
</body>
</html>
"""


def seconds(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return round(float(out))


def card(href, poster, title, length, who, what):
    return (f'<a class="card" href="{href}"><img src="{poster}" alt="" loading="lazy">'
            f'<div><h3>{e(title)}</h3><p class="meta">{length // 60}:{length % 60:02d} · {e(who)}</p><p>{e(what)}</p></div></a>')


home = ['<h1>Explainers</h1>', '<p class="lead">Short narrated videos that explain what each project does, how it works and where it ends.</p>']

for project in PROJECTS:
    out = HERE / project["slug"]
    (out / "media").mkdir(parents=True, exist_ok=True)
    videos = [v for _, group in project["groups"] for v in group]
    cards = {}
    for n, (name, file, transcript, title, who, what) in enumerate(videos):
        source, media = project["videos"] / f"{file}.mp4", out / "media" / f"{name}.mp4"
        if not media.exists() or media.stat().st_mtime < source.stat().st_mtime:
            shutil.copy2(source, media)
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", "5", "-i", str(media), "-frames:v", "1",
                            "-vf", "scale=960:-1", "-q:v", "4", str(out / "media" / f"{name}.jpg")], check=True)
        length = seconds(media)
        cards[name] = card(f"{name}/", f"media/{name}.jpg", title, length, who, what)

        # The transcript file starts with a heading and one line about the file; the narration follows.
        blocks = (project["transcripts"] / f"{transcript}.md").read_text().strip().split("\n\n")[2:]
        spoken = "\n".join(f"<p>{e(b)}</p>" for b in blocks)
        before = f'<a href="../{videos[n - 1][0]}/">← {e(videos[n - 1][3])}</a>' if n else "<span></span>"
        after = f'<a href="../{videos[n + 1][0]}/">{e(videos[n + 1][3])} →</a>' if n + 1 < len(videos) else "<span></span>"
        body = f"""<p class="kicker"><a href="../">{e(project["name"])}</a></p>
<h1>{e(title)}</h1>
<p class="meta">{length // 60}:{length % 60:02d} · For: {e(who)} · Describes release {project["release"]}</p>
<video controls preload="metadata" poster="../media/{name}.jpg" data-name="{project["slug"]}/{name}">
<source src="../media/{name}.mp4" type="video/mp4"></video>
<p class="lead">{e(what)}</p>
<h2>Transcript</h2>
<div class="transcript">
{spoken}
</div>
<nav class="around">{before}{after}</nav>"""
        (out / name).mkdir(exist_ok=True)
        (out / name / "index.html").write_text(page("../../", f"{title} · chief-builder", body))

    body = [f'<p class="kicker"><a href="../">Explainers</a></p>', f'<h1>{e(project["name"])}</h1>',
            f'<p class="lead">{e(project["summary"])}</p>',
            f'<p class="meta">{len(videos)} videos · Describes release {project["release"]} · <a href="{project["repo"]}">The project on GitHub</a></p>']
    for heading, group in project["groups"]:
        body += [f"<h2>{e(heading)}</h2>", '<div class="cards">'] + [cards[v[0]] for v in group] + ["</div>"]
    (out / "index.html").write_text(page("../", f'{project["name"]} · chief-builder', "\n".join(body)))

    first = videos[0][0]
    total = sum(seconds(out / "media" / f"{v[0]}.mp4") for v in videos)
    home += ['<div class="cards">', card(f'{project["slug"]}/', f'{project["slug"]}/media/{first}.jpg', project["name"],
                                         total, f"{len(videos)} videos", project["summary"]), "</div>"]

(HERE / "index.html").write_text(page("", "Explainers · chief-builder", "\n".join(home)))
(HERE / ".nojekyll").write_text("")  # GitHub Pages: serve the files as they are
print("built", sum(len(g) for p in PROJECTS for _, g in p["groups"]), "video pages")
