#!/usr/bin/env python3
"""Build the project presentation: AWS_Voting_App_Presentation.pptx

Run:  python3 make_presentation.py
Output: AWS_Voting_App_Presentation.pptx (same folder)

Design: 16:9, navy/blue/teal palette, one idea per slide,
speaker notes on every slide so the talk flows step by step.
"""
import os

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

NAVY = RGBColor(0x1F, 0x38, 0x64)
BLUE = RGBColor(0x2E, 0x86, 0xDE)
TEAL = RGBColor(0x00, 0xB8, 0xA9)
LIGHT = RGBColor(0xF4, 0xF6, 0xF9)
DARK = RGBColor(0x2B, 0x2B, 0x2B)
GRAY = RGBColor(0x6B, 0x72, 0x80)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x27, 0xAE, 0x60)
PALE = RGBColor(0xBD, 0xD7, 0xEE)
PALE2 = RGBColor(0x9F, 0xB6, 0xD4)
BORDER = RGBColor(0xD5, 0xDB, 0xE4)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = prs.slide_width, prs.slide_height


def slide(bg=WHITE):
    s = prs.slides.add_slide(BLANK)
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, SH)
    r.fill.solid()
    r.fill.fore_color.rgb = bg
    r.line.fill.background()
    r.shadow.inherit = False
    return s


def box(s, x, y, w, h, fill, line=None, round_=True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if round_ else MSO_SHAPE.RECTANGLE
    shp = s.shapes.add_shape(shape_type, x, y, w, h)
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line:
        shp.line.color.rgb = line
        shp.line.width = Pt(1.25)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def text(s, x, y, w, h, content, size=18, color=DARK, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font="Calibri",
         line_spacing=1.0):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    items = content if isinstance(content, list) else [(content, {})]
    for i, (txt, ov) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = ov.get("align", align)
        p.line_spacing = ov.get("line_spacing", line_spacing)
        p.space_after = Pt(ov.get("space_after", 6))
        run = p.add_run()
        run.text = txt
        f = run.font
        f.size = Pt(ov.get("size", size))
        f.bold = ov.get("bold", bold)
        f.color.rgb = ov.get("color", color)
        f.name = ov.get("font", font)
    return tb


def bullets(s, x, y, w, h, items, size=17, gap=8):
    rows = []
    for lvl, txt, bold in items:
        prefix = "" if lvl else "\u25CF  "
        rows.append((prefix + txt, {
            "size": size if lvl == 0 else size - 2,
            "bold": bold,
            "color": DARK if lvl == 0 else GRAY,
            "space_after": gap,
        }))
    return text(s, x, y, w, h, rows)


def header(s, kicker, title, accent=TEAL):
    box(s, 0, 0, SW, Inches(0.16), accent, round_=False)
    text(s, Inches(0.6), Inches(0.42), Inches(12), Inches(0.35), kicker,
         size=14, color=BLUE, bold=True)
    text(s, Inches(0.6), Inches(0.74), Inches(12), Inches(0.8), title,
         size=32, color=NAVY, bold=True)
    return s


def notes(s, txt):
    s.notes_slide.notes_text_frame.text = txt


def step_badge(s, n, x=Inches(11.6), y=Inches(0.45)):
    c = s.shapes.add_shape(MSO_SHAPE.OVAL, x, y, Inches(1.1), Inches(1.1))
    c.fill.solid()
    c.fill.fore_color.rgb = TEAL
    c.line.fill.background()
    c.shadow.inherit = False
    tf = c.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = str(n)
    r.font.size = Pt(40)
    r.font.bold = True
    r.font.color.rgb = WHITE
    return c

# ---------------------------------------------------------------- slide 1
s = slide(NAVY)
box(s, 0, Inches(6.9), SW, Inches(0.6), TEAL, round_=False)
text(s, Inches(0.9), Inches(1.7), Inches(11.5), Inches(1.6),
     "Example Voting App on AWS", size=54, color=WHITE, bold=True)
text(s, Inches(0.9), Inches(3.2), Inches(11), Inches(0.8),
     "From docker-compose to a three-tier cloud deployment "
     "with Terraform and Ansible", size=22, color=PALE)
text(s, Inches(0.9), Inches(5.6), Inches(11), Inches(0.9), [
    ("Docker  \u00b7  Terraform  \u00b7  Ansible  \u00b7  GitHub", {"size": 18, "color": TEAL, "bold": True}),
    ("Sameh  \u2014  December 2026", {"size": 15, "color": PALE2}),
])
notes(s, "Welcome. This project takes a simple five-service voting app from "
         "running locally with docker-compose to a real three-tier deployment "
         "on AWS, fully provisioned and configured as code. I will walk "
         "through each step of the journey.")

# ---------------------------------------------------------------- slide 2
s = slide()
header(s, "AGENDA", "What we'll cover today")
items = [
    "The application \u2014 five small containers working together",
    "The goal \u2014 local demo becomes an AWS deployment, as code",
    "The architecture \u2014 three EC2 hosts, one per tier, inside a custom VPC",
    "Step 1  Dockerize the app and publish the images",
    "Step 2  Terraform: VPC, security groups, EC2 instances",
    "Step 3  Ansible: install Docker and deploy every container",
    "Step 4  Verify end-to-end, then tear down to stop billing",
    "Lessons learned and next steps",
]
bullets(s, Inches(0.9), Inches(1.9), Inches(11.5), Inches(5),
        [(0, t, False) for t in items], size=20, gap=12)
notes(s, "Quick roadmap: first the app itself, then the target architecture, "
         "then the four build steps in the order I actually did them, and "
         "finally what I learned. Roughly fifteen minutes.")

# ---------------------------------------------------------------- slide 3
s = slide()
header(s, "THE APPLICATION", "Five containers, one voting flow")
cards = [
    ("vote", "Web page where users click Vote A or Vote B", "Python \u00b7 Flask", "port 8080"),
    ("redis", "Temporary queue that holds incoming votes", "Redis", "port 6379"),
    ("worker", "Reads votes from Redis, writes them to Postgres", ".NET", ""),
    ("postgres", "Persistent storage for all votes", "PostgreSQL", "port 5432"),
    ("result", "Live results page, updates as votes arrive", "Node.js", "port 80"),
]
cw, ch = Inches(2.35), Inches(3.3)
x0, y0 = Inches(0.6), Inches(2.0)
gap = Inches(0.18)
for i, (name, desc, tech, port) in enumerate(cards):
    x = x0 + i * (cw + gap)
    box(s, x, y0, cw, ch, LIGHT, line=BORDER)
    box(s, x, y0, cw, Inches(0.62), BLUE)
    text(s, x, y0 + Inches(0.1), cw, Inches(0.45), name,
         size=19, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    text(s, x + Inches(0.15), y0 + Inches(0.85), cw - Inches(0.3), Inches(1.7),
         desc, size=13, color=DARK)
    text(s, x + Inches(0.15), y0 + Inches(2.35), cw - Inches(0.3), Inches(0.8), [
        (tech, {"size": 12, "color": GRAY, "bold": True}),
        (port, {"size": 12, "color": TEAL, "bold": True}),
    ])
text(s, Inches(0.9), Inches(5.7), Inches(11.5), Inches(1),
     "User votes \u2192 Redis queues it \u2192 worker moves it into Postgres \u2192 "
     "result page shows the totals live.", size=17, color=NAVY, bold=True)
notes(s, "Keep this slide simple: the app is deliberately small. Vote is the "
         "form users see, Redis buffers votes, the worker persists them, "
         "Postgres stores them, and result displays the live totals. "
         "Everything is a standard published Docker image.")

# ---------------------------------------------------------------- slide 4
s = slide()
header(s, "THE GOAL", "From one laptop to the cloud \u2014 without losing control")
box(s, Inches(0.7), Inches(2.1), Inches(3.6), Inches(2.6), LIGHT, line=BORDER)
text(s, Inches(0.9), Inches(2.3), Inches(3.2), Inches(2.2), [
    ("START", {"size": 14, "color": GRAY, "bold": True}),
    ("docker-compose up", {"size": 18, "color": NAVY, "bold": True}),
    ("Everything on one machine. Fine for a demo, but it is not how "
     "services actually run in production.", {"size": 13, "color": DARK}),
])
box(s, Inches(4.7), Inches(2.1), Inches(3.6), Inches(2.6), LIGHT, line=BORDER)
text(s, Inches(4.9), Inches(2.3), Inches(3.2), Inches(2.2), [
    ("TARGET", {"size": 14, "color": GRAY, "bold": True}),
    ("3 EC2 hosts on AWS", {"size": 18, "color": NAVY, "bold": True}),
    ("Frontend, backend and database on separate machines, inside a "
     "private network.", {"size": 13, "color": DARK}),
])
box(s, Inches(8.7), Inches(2.1), Inches(4.0), Inches(2.6), NAVY)
text(s, Inches(8.9), Inches(2.3), Inches(3.6), Inches(2.2), [
    ("RULE", {"size": 14, "color": TEAL, "bold": True}),
    ("Everything is code", {"size": 18, "color": WHITE, "bold": True}),
    ("Terraform builds the network. Ansible installs the software. "
     "GitHub keeps it all versioned. Nothing is clicked by hand.",
     {"size": 13, "color": PALE}),
])
text(s, Inches(0.9), Inches(5.2), Inches(11.5), Inches(1.5), [
    ("Why this matters:", {"size": 16, "color": NAVY, "bold": True}),
    ("Rebuildable in minutes  \u00b7  reproducible  \u00b7  least-privilege network  \u00b7  "
     "every change reviewable in git", {"size": 15, "color": GRAY}),
])
notes(s, "The point of the exercise is not the app \u2014 it is the pipeline. We "
         "want the same app running across three real machines, but the "
         "entire environment must be reproducible from the repository. No "
         "manual console clicking: Terraform for infrastructure, Ansible for "
         "software, git for history.")

# ---------------------------------------------------------------- slide 5
s = slide()
header(s, "ARCHITECTURE", "Three tiers, one VPC, locked-down by design")
box(s, Inches(0.6), Inches(1.7), Inches(12.1), Inches(5.1), LIGHT, line=BORDER, round_=False)
text(s, Inches(0.85), Inches(1.85), Inches(8), Inches(0.4),
     "VPC 10.0.0.0/16  \u2014  eu-central-1", size=14, color=GRAY, bold=True)
box(s, Inches(0.9), Inches(2.4), Inches(3.7), Inches(4.1),
    RGBColor(0xE8, 0xF4, 0xFD), line=BLUE, round_=False)
text(s, Inches(1.1), Inches(2.5), Inches(3.3), Inches(0.4),
     "Public subnet 10.0.1.0/24", size=12, color=BLUE, bold=True)
box(s, Inches(1.2), Inches(3.1), Inches(3.1), Inches(3.1), BLUE)
text(s, Inches(1.35), Inches(3.25), Inches(2.8), Inches(2.9), [
    ("Instance A", {"size": 17, "color": WHITE, "bold": True}),
    ("frontend + bastion", {"size": 12, "color": PALE}),
    ("vote  \u00b7  result", {"size": 14, "color": WHITE, "bold": True}),
    ("SSH from my IP only", {"size": 11, "color": PALE}),
    ("ports 80 / 8080", {"size": 11, "color": PALE}),
])
box(s, Inches(5.0), Inches(2.4), Inches(7.5), Inches(4.1),
    RGBColor(0xEF, 0xEF, 0xF7), line=NAVY, round_=False)
text(s, Inches(5.2), Inches(2.5), Inches(5), Inches(0.4),
     "Private subnet 10.0.2.0/24", size=12, color=NAVY, bold=True)
box(s, Inches(5.4), Inches(3.1), Inches(3.2), Inches(3.1), NAVY)
text(s, Inches(5.55), Inches(3.25), Inches(2.9), Inches(2.9), [
    ("Instance B", {"size": 17, "color": WHITE, "bold": True}),
    ("backend", {"size": 12, "color": PALE2}),
    ("redis  \u00b7  worker", {"size": 14, "color": WHITE, "bold": True}),
    ("no internet access", {"size": 11, "color": PALE2}),
    ("reachable via ProxyJump", {"size": 11, "color": PALE2}),
])
box(s, Inches(9.0), Inches(3.1), Inches(3.2), Inches(3.1), RGBColor(0x0E, 0x2A, 0x47))
text(s, Inches(9.15), Inches(3.25), Inches(2.9), Inches(2.9), [
    ("Instance C", {"size": 17, "color": WHITE, "bold": True}),
    ("database", {"size": 12, "color": PALE2}),
    ("postgres", {"size": 14, "color": WHITE, "bold": True}),
    ("5432 only from backend", {"size": 11, "color": PALE2}),
    ("named volume pg-data", {"size": 11, "color": PALE2}),
])
text(s, Inches(4.45), Inches(4.4), Inches(0.9), Inches(0.4), "6379 \u2192",
     size=12, color=TEAL, bold=True)
text(s, Inches(0.9), Inches(6.95), Inches(11.5), Inches(0.5),
     "Security groups: frontend \u2190 internet (80/8080, SSH from my IP)  \u00b7  "
     "backend \u2190 frontend only  \u00b7  db \u2190 backend + frontend only",
     size=13, color=GRAY)
notes(s, "This is the heart of the design. One VPC, two subnets. Only "
         "Instance A is public and only for the web ports plus SSH from my "
         "own IP. B and C are private \u2014 they can reach out to pull images, "
         "but nothing on the internet can reach them. Every security group "
         "follows least privilege. I also use A as a bastion, so I reach B "
         "and C with SSH ProxyJump.")

# ---------------------------------------------------------------- slide 6
s = slide()
header(s, "STEP 1", "Dockerize the app and publish the images")
step_badge(s, "1")
bullets(s, Inches(0.9), Inches(1.9), Inches(7.6), Inches(4.6), [
    (0, "Use the official vote / result / worker sources, each already "
        "shipping a Dockerfile", False),
    (0, "docker-compose.yml runs the full stack locally: "
        "5 services, health checks for redis and postgres", False),
    (0, "Images built for the right platform and pushed to Docker Hub "
        "under soa369/*", False),
    (0, "The compose file pulls the published images \u2014 the repo stays "
        "small and any machine can run the demo", False),
    (0, "Fixes along the way: restored WORKDIR /usr/local/app, "
        "port drift (EXPOSE 81 \u2192 80), added libgssapi-krb5-2 to the "
        "worker runtime image", True),
], size=17, gap=10)
box(s, Inches(8.8), Inches(2.0), Inches(3.9), Inches(4.4), NAVY)
text(s, Inches(9.0), Inches(2.2), Inches(3.5), Inches(4.0), [
    ("docker compose up", {"size": 16, "color": TEAL, "font": "Consolas"}),
    ("", {"size": 6}),
    ("vote        \u2192 :8080", {"size": 14, "color": WHITE, "font": "Consolas"}),
    ("result      \u2192 :8081", {"size": 14, "color": WHITE, "font": "Consolas"}),
    ("worker      \u2192 internal", {"size": 14, "color": WHITE, "font": "Consolas"}),
    ("redis       \u2192 :6379", {"size": 14, "color": WHITE, "font": "Consolas"}),
    ("postgres    \u2192 :5432", {"size": 14, "color": WHITE, "font": "Consolas"}),
    ("", {"size": 6}),
    ("Same images later run on the EC2 hosts \u2014 that is the "
     "hand-off to Terraform and Ansible.",
     {"size": 12, "color": PALE}),
])
notes(s, "Step one is boring on purpose: make the app run anywhere. The "
         "compose file wires the five services together with health checks "
         "so postgres is ready before the worker starts. I publish the "
         "built images to Docker Hub so the EC2 hosts can just pull them "
         "later. I hit a few real bugs here \u2014 a corrupted WORKDIR line, "
         "ports drifting to 81, a missing Kerberos library in the .NET "
         "worker \u2014 and fixed each one before moving on.")

# ---------------------------------------------------------------- slide 7
s = slide()
header(s, "STEP 2", "Terraform: build the network and the machines")
step_badge(s, "2")
bullets(s, Inches(0.9), Inches(1.9), Inches(7.6), Inches(4.6), [
    (0, "Remote state first: S3 bucket (versioned) for the state file, "
        "DynamoDB table for locking", True),
    (0, "vpc.tf \u2014 VPC, one public and one private subnet, internet "
        "gateway, route tables", False),
    (0, "security-groups.tf \u2014 one security group per tier, least "
        "privilege (see architecture slide)", False),
    (0, "ec2.tf \u2014 three Ubuntu 24.04 t2.micro instances, key pair "
        "passed as a variable, never in the repo", False),
    (0, "outputs.tf \u2014 prints the three IPs plus a ready-made "
        "ssh_config template with ProxyJump", False),
    (0, "Workflow: terraform plan \u2192 review \u2192 terraform apply", False),
], size=17, gap=10)
box(s, Inches(8.8), Inches(2.0), Inches(3.9), Inches(4.4), LIGHT, line=BORDER)
text(s, Inches(9.0), Inches(2.2), Inches(3.5), Inches(4.0), [
    ("Why a remote state?", {"size": 15, "color": NAVY, "bold": True}),
    ("State in S3 is versioned, so a bad apply can be rolled back.",
     {"size": 13, "color": DARK}),
    ("The DynamoDB lock stops two applies from corrupting it.",
     {"size": 13, "color": DARK}),
    ("The backend lives outside the main stack \u2014 terraform destroy "
     "removes the infrastructure but keeps the state bucket.",
     {"size": 13, "color": DARK}),
])
notes(s, "Step two is the infrastructure. I start with the remote state, "
         "because you want state stored safely before you create anything. "
         "Then the VPC with two subnets, the three security groups we saw on "
         "the architecture slide, and the three EC2 instances. The key pair "
         "name is a variable \u2014 the private key never enters the repo. The "
         "outputs even generate my SSH config, so connecting through the "
         "bastion is copy-paste.")

# ---------------------------------------------------------------- slide 8
s = slide()
header(s, "STEP 3", "Ansible: install software and deploy containers")
step_badge(s, "3")
bullets(s, Inches(0.9), Inches(1.9), Inches(7.6), Inches(4.6), [
    (0, "Why not docker-compose on AWS? The app is split across three "
        "hosts \u2014 compose is single-machine only", True),
    (0, "inventory.ini groups hosts by role: frontend, backend, db", False),
    (0, "install-docker.yml \u2014 Docker engine + compose plugin on all "
        "three hosts", False),
    (0, "deploy.yml \u2014 plain docker run tasks, each guarded by a "
        "docker inspect check so reruns are safe (idempotent)", False),
    (0, "Host wiring: REDIS_HOST \u2192 Instance B, DB_HOST \u2192 Instance C, "
        "PG_HOST \u2192 Instance C, injected from group_vars", False),
    (0, "Secrets: group_vars/all.yml is created from an .example file "
        "and is gitignored", True),
], size=17, gap=10)
box(s, Inches(8.8), Inches(2.0), Inches(3.9), Inches(4.4), NAVY)
text(s, Inches(9.0), Inches(2.2), Inches(3.5), Inches(4.0), [
    ("What lands where", {"size": 15, "color": TEAL, "bold": True}),
    ("Instance A", {"size": 13, "color": WHITE, "bold": True}),
    ("vote (:8080) + result (:80)", {"size": 12, "color": PALE}),
    ("Instance B", {"size": 13, "color": WHITE, "bold": True}),
    ("redis (--protected-mode no) + worker", {"size": 12, "color": PALE}),
    ("Instance C", {"size": 13, "color": WHITE, "bold": True}),
    ("postgres:18-alpine, volume pg-data", {"size": 12, "color": PALE}),
    ("", {"size": 6}),
    ("To redeploy with new config: docker rm -f the container "
     "first, then rerun the playbook.",
     {"size": 12, "color": PALE}),
])
notes(s, "Step three is configuration management. Since the tiers live on "
         "separate machines, compose is out \u2014 instead each host gets its "
         "containers via docker run. The important detail: every task checks "
         "with docker inspect whether the container already exists, so "
         "running the playbook twice does not break anything. That is the "
         "idempotency Ansible is known for. Secrets like the database "
         "password live in a gitignored file, never in the repo.")

# ---------------------------------------------------------------- slide 9
s = slide()
header(s, "STEP 4", "Verify end-to-end \u2014 then tear down")
step_badge(s, "4")
ty = Inches(2.3)
steps = [
    ("apply", "terraform apply\n3 instances up in\neu-central-1"),
    ("connect", "SSH verified\non all hosts,\nProxyJump works"),
    ("deploy", "install-docker,\nthen deploy.yml:\n5 containers running"),
    ("verify", "vote on :8080,\nresults update live\non :80"),
    ("destroy", "terraform destroy\nstops the billing,\nstate bucket kept"),
]
bw, bh = Inches(2.2), Inches(1.7)
x0 = Inches(0.7)
for i, (t, d) in enumerate(steps):
    x = x0 + i * (bw + Inches(0.22))
    col = GREEN if i == 3 else BLUE
    box(s, x, ty, bw, bh, LIGHT, line=col)
    box(s, x, ty, bw, Inches(0.5), col)
    text(s, x, ty + Inches(0.06), bw, Inches(0.4), t, size=15, color=WHITE,
         bold=True, align=PP_ALIGN.CENTER)
    text(s, x + Inches(0.12), ty + Inches(0.62), bw - Inches(0.24), Inches(1.0),
         d, size=12, color=DARK, align=PP_ALIGN.CENTER)
text(s, Inches(0.9), Inches(4.7), Inches(11.5), Inches(1.8), [
    ("What I checked during verification", {"size": 16, "color": NAVY, "bold": True}),
    ("docker logs on each container  \u00b7  docker exec env to confirm host "
     "variables  \u00b7  a real vote cast in the browser and the result page "
     "updating within seconds", {"size": 14, "color": DARK}),
    ("Afterwards: terraform destroy \u2014 the EC2/VPC stack is gone, the S3 "
     "state bucket and DynamoDB lock remain for the next apply.",
     {"size": 14, "color": GRAY}),
])
notes(s, "Step four is proof and cleanup. The timeline shows the actual "
         "sequence: apply, connect, deploy, verify, destroy. Verification "
         "was not just 'the page loads' \u2014 I cast a vote in the browser and "
         "watched the results update live, which proves the whole chain "
         "vote to redis to worker to postgres to result works across three "
         "machines. Then I destroyed the stack so we are not paying for "
         "idle instances.")

# ---------------------------------------------------------------- slide 10
s = slide()
header(s, "CHALLENGES", "Real problems, real fixes")
rows = [
    ("Compose only runs on one machine",
     "Split the stack across EC2 hosts and deploy each container with "
     "Ansible docker run tasks"),
    ("Re-running playbooks broke existing containers",
     "Guard every task with a docker inspect check \u2014 containers are only "
     "created when missing (idempotency)"),
    ("Dockerfiles had drifted / corrupted edits",
     "Rebuilt and retested locally before touching AWS; fixed WORKDIR "
     "and EXPOSE mismatches"),
    ("Redis refused remote connections",
     "Started it with --protected-mode no, restricted by the security "
     "group instead of the app"),
    ("Keeping the deployment cheap",
     "t2.micro free tier, verified end-to-end, then terraform destroy"),
]
y = Inches(1.9)
for prob, fix in rows:
    box(s, Inches(0.7), y, Inches(5.9), Inches(0.82), LIGHT, line=BORDER)
    text(s, Inches(0.9), y + Inches(0.13), Inches(5.5), Inches(0.6), prob,
         size=14, color=DARK, bold=True)
    ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(6.75),
                            y + Inches(0.21), Inches(0.7), Inches(0.4))
    ar.fill.solid()
    ar.fill.fore_color.rgb = TEAL
    ar.line.fill.background()
    ar.shadow.inherit = False
    box(s, Inches(7.6), y, Inches(5.1), Inches(0.82), RGBColor(0xE9, 0xF7, 0xF3),
        line=TEAL)
    text(s, Inches(7.8), y + Inches(0.13), Inches(4.7), Inches(0.6), fix,
         size=13, color=DARK)
    y += Inches(1.0)
notes(s, "I want to be honest about the hard parts, because these are the "
         "things you actually hit. The biggest mental shift was giving up "
         "compose on AWS. The second was idempotency \u2014 a naive playbook "
         "fails the second time you run it. Everything else was classic "
         "debugging: ports, protected mode, corrupted files. Each fix is "
         "small; the pattern is always reproduce locally, fix, re-push.")

# ---------------------------------------------------------------- slide 11
s = slide()
header(s, "COST & SECURITY", "What it costs, and what I protected")
box(s, Inches(0.7), Inches(2.0), Inches(5.9), Inches(4.4), LIGHT, line=BORDER)
text(s, Inches(0.95), Inches(2.2), Inches(5.4), Inches(4.0), [
    ("Cost control", {"size": 17, "color": NAVY, "bold": True}),
    ("3 \u00d7 t2.micro inside the AWS free tier \u2014 no charge while it ran.",
     {"size": 14, "color": DARK}),
    ("eu-central-1, on-demand, no reserved capacity.",
     {"size": 14, "color": DARK}),
    ("Stack destroyed after verification \u2192 billing stops.",
     {"size": 14, "color": DARK}),
    ("Only leftover: the S3 state bucket + DynamoDB lock (a few cents, "
     "deleted manually when no longer needed).",
     {"size": 14, "color": DARK}),
])
box(s, Inches(6.9), Inches(2.0), Inches(5.8), Inches(4.4), NAVY)
text(s, Inches(7.15), Inches(2.2), Inches(5.3), Inches(4.0), [
    ("Security posture", {"size": 17, "color": TEAL, "bold": True}),
    ("Only the frontend host is internet-facing (80/8080).",
     {"size": 14, "color": WHITE}),
    ("SSH restricted to a single IP; private hosts reached via ProxyJump.",
     {"size": 14, "color": WHITE}),
    ("Private subnet hosts have no inbound internet path.",
     {"size": 14, "color": WHITE}),
    ("Key pair passed as a variable \u2014 no private keys in git.",
     {"size": 14, "color": WHITE}),
    ("DB password in a gitignored group_vars file, not in the repo.",
     {"size": 14, "color": WHITE}),
])
notes(s, "Two slides in one: money and security. On cost, everything fit in "
         "the free tier and I destroyed the stack right after verifying, so "
         "the only ongoing charge is the tiny state bucket. On security, "
         "the design is least-privilege by construction: one public host, "
         "IP-restricted SSH, private subnets, no secrets in git.")

# ---------------------------------------------------------------- slide 12
s = slide(NAVY)
box(s, 0, Inches(6.9), SW, Inches(0.6), TEAL, round_=False)
text(s, Inches(0.9), Inches(1.3), Inches(11.5), Inches(1.0),
     "Takeaways", size=40, color=WHITE, bold=True)
text(s, Inches(0.9), Inches(2.6), Inches(11.5), Inches(3.0), [
    ("\u25CF  Infrastructure as code makes the environment reproducible and "
     "reviewable \u2014 the whole stack is a few dozen lines of Terraform",
     {"size": 18, "color": WHITE, "bold": True, "space_after": 12}),
    ("\u25CF  Separation of concerns: Docker packages, Terraform provisions, "
     "Ansible configures", {"size": 18, "color": WHITE, "space_after": 12}),
    ("\u25CF  Least-privilege networking is not extra work \u2014 it is just how "
     "the security groups were written", {"size": 18, "color": WHITE, "space_after": 12}),
    ("\u25CF  Idempotency is what makes automation trustworthy on reruns",
     {"size": 18, "color": WHITE, "space_after": 12}),
])
text(s, Inches(0.9), Inches(5.6), Inches(11.5), Inches(1.0), [
    ("Next steps:  live demo of the running app  \u00b7  optional: load "
     "balancer + autoscaling, HTTPS, CI/CD pipeline", {"size": 15,
     "color": PALE}),
])
text(s, Inches(0.9), Inches(6.25), Inches(11.5), Inches(0.5),
     "Thank you \u2014 questions welcome.", size=20, color=TEAL, bold=True)
notes(s, "Close on the principles, not the tooling. The durable lesson is "
         "that infrastructure should be code: reviewable, reproducible, and "
         "cheap to throw away. Then move to the live demo or Q&A.")

out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "AWS_Voting_App_Presentation.pptx")
prs.save(out)
print("Saved", out)
