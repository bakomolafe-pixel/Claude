#!/usr/bin/env python3
"""Generate 60 Instagram carousel SVG slides + preview HTML for Midas Advantage.

Run: python3 generate_slides.py
Output: slides/carousel-XX/slide-Y.svg (60 files) + slides/index.html
"""
import textwrap
from pathlib import Path

# ========== DESIGN SYSTEM ==========
WIDTH, HEIGHT = 1080, 1350
BG = "#5BBFC4"          # teal background
GRAY = "#A6AAB0"        # headline top line
NAVY = "#1F1F4D"        # headline bottom line + accents
NAVY_DEEP = "#0F1B3D"   # body copy
WHITE = "#FFFFFF"
ROAD = "#1A1A1A"
CAR = "#FFC107"
GOLD = "#F4C542"
FF = "'Poppins','Helvetica Neue',Arial,sans-serif"

# Five road shapes — one per slide position. Car progresses across 1-5.
ROAD_PATHS = [
    "M -100 1100 C 200 980, 500 1280, 800 1080 S 1180 970, 1200 1100",
    "M -100 1280 Q 540 950, 1180 1280",
    "M -100 1100 C 300 1050, 400 1290, 700 1190 S 1100 1060, 1200 1160",
    "M -100 1290 C 300 1180, 700 1080, 1200 1010",
    "M -100 1150 C 300 1100, 600 1230, 900 1100 L 1180 1100",
]
CAR_POS = [
    (170, 1075, 6),
    (340, 1075, -28),
    (560, 1240, 8),
    (770, 1085, -12),
    (940, 1090, 0),
]

# ========== SVG HELPERS ==========
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def wrap(text, max_chars):
    out = []
    for line in text.split("\n"):
        if not line.strip():
            out.append("")
            continue
        out.extend(textwrap.wrap(line, width=max_chars, break_long_words=False))
    return out

def text_block(x, y, lines, size, color, weight=600, lh=1.18, anchor="start"):
    if not lines:
        return ""
    dy = int(size * lh)
    parts = [f'<text x="{x}" y="{y}" font-family="{FF}" font-size="{size}" '
             f'font-weight="{weight}" fill="{color}" text-anchor="{anchor}">']
    for i, ln in enumerate(lines):
        parts.append(f'<tspan x="{x}" dy="{0 if i == 0 else dy}">{esc(ln)}</tspan>')
    parts.append('</text>')
    return "\n".join(parts)

def logo(x, y, color=NAVY, size="md"):
    if size == "sm":
        r, fs1, fs2, gap = 16, 14, 9, 28
    else:
        r, fs1, fs2, gap = 22, 18, 11, 38
    return f'''<g transform="translate({x} {y})">
  <circle cx="0" cy="0" r="{r}" fill="{GOLD}" stroke="{NAVY}" stroke-width="2"/>
  <text x="0" y="{r*0.34}" font-family="{FF}" font-size="{int(r*1.05)}" font-weight="900" fill="{NAVY}" text-anchor="middle">M</text>
  <text x="{gap}" y="-{int(r*0.18)}" font-family="{FF}" font-size="{fs1}" font-weight="800" fill="{color}" letter-spacing="1">MIDAS ADVANTAGE</text>
  <text x="{gap}" y="{int(r*0.65)}" font-family="{FF}" font-size="{fs2}" font-weight="500" fill="{color}" letter-spacing="2.5">DIGITAL · BRAND · SOCIAL</text>
</g>'''

def car(x, y, rot):
    return f'''<g transform="translate({x} {y}) rotate({rot})">
  <rect x="-26" y="-46" width="52" height="92" rx="14" fill="{CAR}" stroke="{NAVY}" stroke-width="2.5"/>
  <path d="M -22 -32 L 22 -32 L 18 -8 L -18 -8 Z" fill="#1F2937"/>
  <path d="M -18 12 L 18 12 L 22 36 L -22 36 Z" fill="#1F2937"/>
  <rect x="-30" y="-22" width="4" height="8" fill="{NAVY}"/>
  <rect x="26" y="-22" width="4" height="8" fill="{NAVY}"/>
  <line x1="-14" y1="0" x2="14" y2="0" stroke="{NAVY}" stroke-width="1.5" opacity="0.4"/>
</g>'''

def road(idx):
    p = ROAD_PATHS[idx]
    return f'''<g>
  <path d="{p}" stroke="{ROAD}" stroke-width="118" fill="none" stroke-linecap="round"/>
  <path d="{p}" stroke="{WHITE}" stroke-width="4" stroke-dasharray="22 22" fill="none" stroke-linecap="round"/>
</g>'''

def slide_num(num):
    return f'<text x="{WIDTH-70}" y="105" font-family="{FF}" font-size="60" font-weight="900" fill="{WHITE}" text-anchor="end">{num:02d}</text>'

def save_badge():
    return f'''<g transform="translate({WIDTH-260} {HEIGHT-72})">
  <text x="0" y="0" font-family="{FF}" font-size="22" font-weight="700" fill="{NAVY}">Save for later</text>
  <path d="M 188 -22 L 218 -22 L 218 12 L 203 0 L 188 12 Z" fill="{NAVY}"/>
</g>'''

def swipe_arrow():
    return f'''<g transform="translate({WIDTH-220} {HEIGHT-72})">
  <text x="0" y="0" font-family="{FF}" font-size="22" font-weight="700" fill="{NAVY}">Swipe</text>
  <path d="M 80 -8 L 140 -8 M 128 -22 L 142 -8 L 128 6" stroke="{NAVY}" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
</g>'''

def cta_pill(text, y=830):
    w = max(380, len(text) * 26 + 80)
    return f'''<g transform="translate({WIDTH//2} {y})">
  <rect x="{-w//2}" y="-46" width="{w}" height="92" rx="46" fill="{NAVY}" stroke="{GOLD}" stroke-width="3"/>
  <text x="0" y="11" font-family="{FF}" font-size="30" font-weight="800" fill="{WHITE}" text-anchor="middle" letter-spacing="2">{esc(text)}</text>
</g>'''

def fonts_defs():
    return ('<defs><style type="text/css">@import url('
            "'https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;700;800;900&amp;display=swap'"
            ');</style></defs>')

def svg_open():
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}">'

# ========== SLIDE TEMPLATES ==========
def render_hook(idx, top, bottom, sub):
    parts = [svg_open(), fonts_defs(),
             f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>',
             road(idx), car(*CAR_POS[idx]),
             logo(80, 90), slide_num(idx + 1)]
    top_lines = wrap(top, 24)
    bot_lines = wrap(bottom, 18)
    y = 360
    parts.append(text_block(80, y, top_lines, 54, GRAY, weight=900))
    y += int(54 * 1.18 * len(top_lines)) + 18
    parts.append(text_block(80, y, bot_lines, 80, NAVY, weight=900))
    y += int(80 * 1.1 * len(bot_lines)) + 50
    parts.append(text_block(80, y, wrap(sub, 42), 32, NAVY_DEEP, weight=500))
    parts.append(save_badge())
    parts.append('</svg>')
    return "\n".join(parts)

def render_body(idx, top, bottom, body, bullets=None):
    parts = [svg_open(), fonts_defs(),
             f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>',
             road(idx), car(*CAR_POS[idx]),
             slide_num(idx + 1)]
    y = 230
    if top:
        top_lines = wrap(top, 26)
        parts.append(text_block(80, y, top_lines, 50, GRAY, weight=900))
        y += int(50 * 1.18 * len(top_lines)) + 14
    bot_lines = wrap(bottom, 19)
    parts.append(text_block(80, y, bot_lines, 70, NAVY, weight=900))
    y += int(70 * 1.1 * len(bot_lines)) + 50
    body_lines = wrap(body, 44)
    parts.append(text_block(80, y, body_lines, 30, NAVY_DEEP, weight=500))
    y += int(30 * 1.35 * len(body_lines)) + 26
    if bullets:
        for b in bullets:
            parts.append(f'<circle cx="100" cy="{y-10}" r="6" fill="{NAVY}"/>')
            blines = wrap(b, 40)
            parts.append(text_block(128, y, blines, 26, NAVY_DEEP, weight=600))
            y += int(26 * 1.3 * len(blines)) + 12
    parts.append(logo(80, HEIGHT - 80, size="sm"))
    parts.append(swipe_arrow())
    parts.append('</svg>')
    return "\n".join(parts)

def render_cta(idx, top, bottom, body, cta_text):
    parts = [svg_open(), fonts_defs(),
             f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>',
             road(idx), car(*CAR_POS[idx]),
             slide_num(idx + 1)]
    y = 230
    parts.append(text_block(80, y, wrap(top, 26), 50, GRAY, weight=900))
    y += int(50 * 1.18 * len(wrap(top, 26))) + 14
    bot_lines = wrap(bottom, 18)
    parts.append(text_block(80, y, bot_lines, 76, NAVY, weight=900))
    y += int(76 * 1.1 * len(bot_lines)) + 40
    parts.append(text_block(80, y, wrap(body, 42), 30, NAVY_DEEP, weight=500))
    parts.append(cta_pill(cta_text, y=830))
    parts.append(logo(80, HEIGHT - 80, size="sm"))
    parts.append('</svg>')
    return "\n".join(parts)

# ========== CONTENT — 12 CAROUSELS ==========
CAROUSELS = [
    {"id": 1, "name": "Website Costing Customers", "slides": [
        {"k": "hook", "t": "YOUR WEBSITE MIGHT BE", "b": "SILENTLY KILLING SALES",
         "sub": "5 red flags business owners ignore — until the money stops coming in."},
        {"k": "body", "t": "SIGN #1", "b": "LOADS LIKE 2010",
         "body": "If your site takes more than 3 seconds to load, 53% of visitors are already gone. They didn't bounce — they were pushed."},
        {"k": "body", "t": "SIGN #2", "b": "BROKEN ON MOBILE",
         "body": "7 of 10 visitors are on a phone. If buttons overlap or text is tiny, they're not buying — they're judging.",
         "bullets": ["#3 · No clear call-to-action", "#4 · Outdated, DIY visuals", "#5 · Zero trust signals"]},
        {"k": "body", "t": "THE INSIGHT", "b": "A SITE IS A SALESPERSON",
         "body": "Every second of friction = a customer choosing your competitor. One rebuild took our client from 4 to 38 inquiries a month."},
        {"k": "cta", "t": "LET'S FIX IT", "b": "FREE AUDIT",
         "body": "Get a no-cost website audit. We'll show you exactly what's leaking money — and how to plug it.",
         "cta": 'DM "AUDIT"'}
    ]},
    {"id": 2, "name": "Zero to Six Figures in 90 Days", "slides": [
        {"k": "hook", "t": "FROM ZERO TO", "b": "6 FIGURES IN 90 DAYS",
         "sub": "A real Midas Advantage case study. No filters. No fluff. Just the playbook."},
        {"k": "body", "t": "DAY 0", "b": "THE STARTING LINE",
         "body": "Great product. Canva logo. Empty Instagram. Zero monthly revenue. Sound familiar? Most brands die here."},
        {"k": "body", "t": "WE BUILT", "b": "A MACHINE",
         "body": "We didn't run ads first. We built a system, in this order:",
         "bullets": ["Brand identity that earns trust",
                     "Website that converts visitors",
                     "30 days of scroll-stopping content",
                     "Paid ads on the proven offer"]},
        {"k": "body", "t": "DAY 90", "b": "THE FINISH LINE",
         "body": "12,400 new followers. 3,200 monthly site visits. Sold-out launch by week 11. 6-figure monthly revenue.",
         "bullets": ["Same product. New system.",
                     "Same founder. New positioning."]},
        {"k": "cta", "t": "YOUR BRAND", "b": "IS NEXT",
         "body": "We don't just make things look pretty. We build systems that print money. Limited slots open this quarter.",
         "cta": 'DM "PLAYBOOK"'}
    ]},
    {"id": 3, "name": "7 Graphic Design Mistakes", "slides": [
        {"k": "hook", "t": "YOU LOSE TRUST", "b": "BEFORE YOU SAY HELLO",
         "sub": "7 design mistakes that quietly tell people: don't take me seriously."},
        {"k": "body", "t": "MISTAKES 1-3", "b": "FONT DISASTERS",
         "body": "Typography is 80% of design. Get this wrong and nothing else matters.",
         "bullets": ["#1 · More than 2 fonts in one design",
                     "#2 · Comic Sans, Papyrus on serious work",
                     "#3 · Tiny text nobody reads on mobile"]},
        {"k": "body", "t": "MISTAKES 4-5", "b": "COLOUR CRIMES",
         "body": "Colour is recognition. If yours changes every post, customers don't remember you.",
         "bullets": ["#4 · Clashing colours that scream",
                     "#5 · A new palette every single post"]},
        {"k": "body", "t": "MISTAKES 6-7", "b": "THE BIG TWO",
         "body": "These are the dead giveaways customers feel before they can name them.",
         "bullets": ["#6 · A blurry, stretched logo",
                     "#7 · Canva-template sameness"]},
        {"k": "cta", "t": "WE FIX BRANDS", "b": "THAT FEEL OFF",
         "body": "Identity systems, logos, and content templates that earn instant trust — built by Midas Advantage.",
         "cta": 'DM "BRAND"'}
    ]},
    {"id": 4, "name": "Website in 7 Days", "slides": [
        {"k": "hook", "t": "7 DAYS · 1 WEBSITE", "b": "ZERO SHORTCUTS",
         "sub": "Behind the scenes of a real Midas Advantage build — wireframe to launch."},
        {"k": "body", "t": "DAYS 1-2", "b": "DISCOVER + WIREFRAME",
         "body": "We don't open Figma yet. First we ask: who's buying, what stops them, what makes them say yes? Then we sketch the journey."},
        {"k": "body", "t": "DAYS 3-4", "b": "DESIGN THAT SELLS",
         "body": "Hi-fi mockups in the brand's exact identity. Every section earns its place. No decoration — only conversion."},
        {"k": "body", "t": "DAYS 5-6", "b": "BUILD + INTEGRATE",
         "body": "Clean code. Mobile-first. Fast hosting. Forms, payments, analytics, CRM — wired up. Tested on 12 devices before launch."},
        {"k": "cta", "t": "DAY 7", "b": "GO LIVE",
         "body": "A site the client is proud to share — and customers actually buy from. Want yours next?",
         "cta": 'DM "WEB"'}
    ]},
    {"id": 5, "name": "Anatomy of a Viral Post", "slides": [
        {"k": "hook", "t": "WHY SOME POSTS", "b": "EXPLODE & YOURS DON'T",
         "sub": "The anatomy of a viral post — broken down piece by piece."},
        {"k": "body", "t": "PART 1", "b": "THE HOOK",
         "body": "81% of users decide in the first 3 seconds. Strong hooks use a question, a bold claim, or a pattern interrupt. \"Most brands get this wrong\" beats \"Hi guys\" every time."},
        {"k": "body", "t": "PART 2", "b": "WHAT KEEPS THEM",
         "body": "Visual rhythm is everything. The brain craves clarity and pace.",
         "bullets": ["One focal point per frame",
                     "Captions even with audio on",
                     "Short sentences. White space."]},
        {"k": "body", "t": "PART 3", "b": "WHAT MAKES THEM ACT",
         "body": "Most posts ask for too many things at once. Pick one.",
         "bullets": ["One CTA — not five",
                     "Posted when YOUR audience is online",
                     "Engaged with for 30 mins after"]},
        {"k": "cta", "t": "WE BUILD", "b": "VIRAL SYSTEMS",
         "body": "Midas Advantage runs full social management for brands tired of guessing. Strategy, content, posting, growth.",
         "cta": 'DM "SOCIAL"'}
    ]},
    {"id": 6, "name": "Video Editing Secrets", "slides": [
        {"k": "hook", "t": "WHY THEIR VIDEOS", "b": "LOOK 10X PRICIER",
         "sub": "It's not the camera. It's these 4 editing moves anyone can apply."},
        {"k": "body", "t": "SECRET #1+2", "b": "COLOUR + LIGHT",
         "body": "The premium look starts in post-production, not on set.",
         "bullets": ["#1 · Cinematic colour grading",
                     "#2 · Match exposure across cuts"]},
        {"k": "body", "t": "SECRET #3", "b": "MOTION THAT FLOWS",
         "body": "Cheap edits cut. Premium edits flow. Smooth easing curves, micro-zooms on key frames, kinetic type that hits with the beat — not on top of it."},
        {"k": "body", "t": "SECRET #4", "b": "SOUND IS HALF",
         "body": "Layered audio: transition whoosh, ambient bed, clean voice, subtle bass on cuts. Mute any premium ad — it falls apart. That's the trick."},
        {"k": "cta", "t": "LOOK LIKE THE", "b": "BIG BRANDS",
         "body": "Reels, ads, brand films, product videos — edited by Midas Advantage to make you look 10x more expensive.",
         "cta": 'DM "VIDEO"'}
    ]},
    {"id": 7, "name": "Digital Partner Not Freelancer", "slides": [
        {"k": "hook", "t": "FREELANCER FINISHES TASKS", "b": "PARTNER GROWS YOU",
         "sub": "The difference will cost — or save — you millions."},
        {"k": "body", "t": "THE TRAP", "b": "FREELANCER LOOP",
         "body": "Hire a logo guy. Then a website guy. Then a video guy. Then a social intern. Nothing connects. Nothing compounds. You're paying 4 people to dilute one brand."},
        {"k": "body", "t": "WHAT", "b": "A PARTNER DOES",
         "body": "A real partner doesn't just deliver — they think.",
         "bullets": ["Owns your strategy, not deliverables",
                     "Connects design + web + social",
                     "Reports revenue, not likes",
                     "Stays after launch"]},
        {"k": "body", "t": "THE RESULT", "b": "ONE STORY",
         "body": "Brand recognisable everywhere. Site converts because design and copy align. Reels match website match logo match ads. That's a brand. Not a vibe."},
        {"k": "cta", "t": "MIDAS = YOUR", "b": "DIGITAL PARTNER",
         "body": "Web, brand, video, social. One team. One system. Endless growth.",
         "cta": 'BOOK A FREE CALL'}
    ]},
    {"id": 8, "name": "Real Cost of Cheap Design", "slides": [
        {"k": "hook", "t": "SAVED 20K ON DESIGN.", "b": "LOST 2M IN SALES",
         "sub": "The hidden price of cheap branding — and how to spot it before you pay."},
        {"k": "body", "t": "WHAT CHEAP", "b": "ACTUALLY BUYS",
         "body": "It looks like a discount. It works like a tax.",
         "bullets": ["Logo that breaks at small sizes",
                     "Files you can't ever edit again",
                     "Templates 200 brands also use",
                     "A 'designer' who ghosts you"]},
        {"k": "body", "t": "REAL COST", "b": "PERCEPTION",
         "body": "Customers don't read your About page first. They see your visuals and decide if you're serious in 0.5 seconds. Cheap design tells them no before you say a word."},
        {"k": "body", "t": "THE PROOF", "b": "ONE REBRAND. 3X PRICE",
         "body": "A skincare client raised her prices 3x after a Midas Advantage rebrand — and sold MORE. Same product. New perception. That's the ROI."},
        {"k": "cta", "t": "STOP SAVING PENNIES,", "b": "LOSING CUSTOMERS",
         "body": "Premium brand identity systems. Built once. Used forever. By Midas Advantage.",
         "cta": 'DM "REBRAND"'}
    ]},
    {"id": 9, "name": "Content Pillars 101", "slides": [
        {"k": "hook", "t": "STARING AT A", "b": "BLANK FEED?",
         "sub": "You don't have a content problem. You have a pillar problem. Here are the only 4 you need."},
        {"k": "body", "t": "PILLAR 1+2", "b": "EDUCATE & ENTERTAIN",
         "body": "These build authority and personality at the same time.",
         "bullets": ["EDUCATE · teach one new thing",
                     "ENTERTAIN · story, meme, BTS"]},
        {"k": "body", "t": "PILLAR 3+4", "b": "INSPIRE & SELL",
         "body": "Yes — you're allowed to actually sell. Here's the mix.",
         "bullets": ["INSPIRE · client wins, transformations",
                     "SELL · offers, testimonials, CTAs"]},
        {"k": "body", "t": "ROTATE", "b": "FOREVER",
         "body": "A simple weekly mix that never runs dry:",
         "bullets": ["Mon · Educate", "Wed · Inspire",
                     "Fri · Entertain", "Sun · Sell"]},
        {"k": "cta", "t": "OR LET US", "b": "RUN IT FOR YOU",
         "body": "Midas Advantage builds, posts, and grows social accounts so you can run your business.",
         "cta": 'DM "MANAGE"'}
    ]},
    {"id": 10, "name": "Brand Glow-Ups", "slides": [
        {"k": "hook", "t": "SAME OWNER.", "b": "DIFFERENT BANK",
         "sub": "3 brand glow-ups that doubled (or tripled) revenue. Swipe."},
        {"k": "body", "t": "CASE 1", "b": "FOOD BRAND",
         "body": "BEFORE → blurry phone photos, 3 different logos in 3 different colours.\nAFTER → unified visuals, one identity.\nRESULT → orders up 140% in 60 days."},
        {"k": "body", "t": "CASE 2", "b": "CONSULTING FIRM",
         "body": "BEFORE → 'Microsoft Word' website, no clear offer.\nAFTER → conversion-built site, booking calendar embedded.\nRESULT → 4.2M closed in 90 days."},
        {"k": "body", "t": "CASE 3", "b": "SKINCARE LINE",
         "body": "BEFORE → mismatched packaging, generic grid.\nAFTER → cohesive identity, scroll-stopping reels.\nRESULT → sold out 2x. Doubled product price."},
        {"k": "cta", "t": "YOUR GLOW-UP", "b": "IS NEXT",
         "body": "We design brands people don't just like — they pay more for. Spots open this month.",
         "cta": 'DM "GLOWUP"'}
    ]},
    {"id": 11, "name": "5-Second Rule", "slides": [
        {"k": "hook", "t": "5 SECONDS BEFORE", "b": "THEY LEAVE FOREVER",
         "sub": "What your homepage must answer before the 5-second mark."},
        {"k": "body", "t": "QUESTION 1", "b": "WHAT DO YOU DO?",
         "body": "A vague hero ('Welcome to our website') is an instant exit. Answer WHAT you do and WHO it's for in one line, above the fold."},
        {"k": "body", "t": "QUESTION 2", "b": "WHY SHOULD I CARE?",
         "body": "Show the result, not the process. Customers don't buy 'web design' — they buy 'more bookings.' Lead with their outcome, not your service."},
        {"k": "body", "t": "QUESTION 3", "b": "WHAT'S NEXT?",
         "body": "No clear button = no action. ONE primary CTA above the fold. One. Not 'contact, about, services, blog, careers' all fighting for the same click."},
        {"k": "cta", "t": "WE DESIGN SITES", "b": "THAT PASS THE TEST",
         "body": "Fast. Clear. Built to convert. By Midas Advantage.",
         "cta": 'DM "WEBSITE"'}
    ]},
    {"id": 12, "name": "Reels vs Static in 2026", "slides": [
        {"k": "hook", "t": "REELS OR STATICS?", "b": "WRONG QUESTION",
         "sub": "What's actually moving the needle for brands in 2026."},
        {"k": "body", "t": "REELS", "b": "WIN AT DISCOVERY",
         "body": "Instagram pushes them harder than anything else. Use them to reach strangers.",
         "bullets": ["Reach new eyeballs fast",
                     "Build emotional trust",
                     "Show personality, BTS, process"]},
        {"k": "body", "t": "STATICS", "b": "WIN AT CONVERSION",
         "body": "Carousels and statics dominate the algorithm signal that matters most: saves.",
         "bullets": ["Saves & shares = top signal",
                     "Educate, list benefits, break offers",
                     "Live on profile, convert visitors"]},
        {"k": "body", "t": "THE ANSWER", "b": "STACK THEM ALL",
         "body": "Reels bring strangers in. Carousels turn them into believers. Stories sell to them. Use all three or play on hard mode."},
        {"k": "cta", "t": "WE RUN", "b": "THE WHOLE STACK",
         "body": "Reels, carousels, stories, ads — produced and posted by Midas Advantage so your brand grows while you sleep.",
         "cta": 'DM "GROWTH"'}
    ]},
]

# ========== MAIN ==========
def main():
    base = Path(__file__).parent / "slides"
    base.mkdir(exist_ok=True)
    preview = []

    for c in CAROUSELS:
        cdir = base / f"carousel-{c['id']:02d}"
        cdir.mkdir(exist_ok=True)
        for i, s in enumerate(c["slides"]):
            if s["k"] == "hook":
                svg = render_hook(i, s["t"], s["b"], s["sub"])
            elif s["k"] == "body":
                svg = render_body(i, s["t"], s["b"], s["body"], s.get("bullets"))
            else:
                svg = render_cta(i, s["t"], s["b"], s["body"], s["cta"])
            out = cdir / f"slide-{i+1}.svg"
            out.write_text(svg)
            preview.append((c["id"], c["name"], i + 1, f"carousel-{c['id']:02d}/slide-{i+1}.svg"))

    # Generate index.html preview gallery
    html = ['<!DOCTYPE html>', '<html lang="en">', '<head>',
            '<meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            '<title>Midas Advantage — Carousel Preview</title>',
            '<style>',
            'body{font-family:"Poppins","Helvetica Neue",Arial,sans-serif;background:#f5f5f5;padding:32px;max-width:1500px;margin:0 auto;color:#1F1F4D}',
            'h1{margin:0 0 8px;font-size:32px}',
            'p.lead{margin:0 0 32px;color:#555}',
            'h2{margin:48px 0 16px;padding-bottom:10px;border-bottom:3px solid #5BBFC4;font-size:20px}',
            '.row{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}',
            '.card{background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 4px 14px rgba(0,0,0,.08);transition:transform .15s ease}',
            '.card:hover{transform:translateY(-3px)}',
            '.card a{text-decoration:none;color:inherit;display:block}',
            '.card img,.card object{display:block;width:100%;height:auto;background:#5BBFC4}',
            '.cap{padding:8px 12px;font-size:12px;font-weight:700;background:#fafafa;border-top:1px solid #eee}',
            '@media(max-width:900px){.row{grid-template-columns:repeat(2,1fr)}}',
            '</style></head><body>',
            '<h1>Midas Advantage — 12 Instagram Carousels</h1>',
            '<p class="lead">60 slides · 1080×1350 · click any slide to open the SVG full-size. Right-click → Save As to export.</p>']
    cur = 0
    for cid, cname, snum, path in preview:
        if cid != cur:
            if cur != 0:
                html.append('</div>')
            html.append(f'<h2>Carousel {cid:02d} · {cname}</h2><div class="row">')
            cur = cid
        html.append(f'<div class="card"><a href="{path}" target="_blank"><object data="{path}" type="image/svg+xml"></object><div class="cap">Slide {snum}</div></a></div>')
    html.append('</div></body></html>')
    (base / "index.html").write_text("\n".join(html))
    print(f"Generated {len(preview)} slides + preview gallery in {base}")

if __name__ == "__main__":
    main()
