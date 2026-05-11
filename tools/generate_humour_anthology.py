from __future__ import annotations

import re
import shutil
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TODAY = "2026-05-12"


MECHANISMS = {
    "Misdirection": "The setup quietly points one way, then the punchline turns the meaning somewhere else.",
    "Rule of Three": "Two items establish a rhythm, and the third breaks it.",
    "Double Meanings": "One word or phrase carries two meanings at once.",
    "Puns & Homophones": "The joke depends on similar sounds, spelling, or word shape.",
    "Understatement": "The wording is deliberately too small for the situation.",
    "Overstatement": "The wording makes a normal problem absurdly huge.",
    "Sarcasm & Irony": "The literal words and the intended meaning pull in opposite directions.",
    "Deadpan": "The sentence stays calm while the situation is ridiculous.",
    "Anti-Jokes": "The joke refuses the expected punchline and becomes funny by being flat.",
    "Callback": "A later line becomes funnier because it echoes an earlier idea.",
    "Escalation": "The joke keeps raising the stakes until the situation is absurd.",
    "Bathos": "Something grand drops suddenly into something ordinary.",
    "The Unsaid Part": "The humour comes from what the speaker avoids saying directly.",
    "Literal-Mindedness": "Someone treats figurative language as if it were literal.",
    "Social Awkwardness": "The joke turns small social discomfort into the main event.",
    "Incongruity": "Two things that do not belong together are placed side by side.",
    "Debugging": "A technical problem becomes funny because the investigation feels more human than mechanical.",
}


CULTURE_NOTES = {
    "British vs American Tone": "English humour often changes with tone: dry refusal, bright friendliness, or polite disaster.",
    "Internet Generations": "Internet jokes age quickly, but many formats share durable habits of irony and self-mockery.",
    "Meme Literacy": "Meme humour often depends on shared formats, captions, and the pleasure of recognizing the pattern.",
    "Technical Project Culture": "Technical teams joke about uncertainty, estimates, tools, meetings, and systems that resist being understood.",
    "Engineering Communication": "Engineering jokes often compress disagreement into calm, polite, dangerously precise language.",
    "Workplace Small Talk": "Office humour turns polite routine into a way to complain safely.",
    "Dating App Humour": "Dating jokes often work through mismatch between hope, self-presentation, and blunt reality.",
    "Politeness and Insults": "English can hide criticism inside soft wording, which makes polite insults especially useful for humour.",
    "Self-Deprecation": "A speaker lowers their own status to sound charming, honest, or safely ridiculous.",
    "Complaining as Bonding": "People often use mild complaint as a friendly social ritual.",
    "American Optimism vs British Pessimism": "Some humour contrasts cheerful confidence with suspicious understatement.",
    "Why Native Speakers Find This Funny": "Native-speaker humour often relies on implication, rhythm, social context, and tone.",
}


INDEX_FILES = [
    "Start With These 50",
    "Best One-Liners",
    "Best Dialogue Jokes",
    "Jokes by Mood",
    "Jokes by Rating",
    "Jokes by Mechanism",
    "Jokes by Topic",
    "Engineering & CS Map",
    "Internet Culture Map",
    "British Humour Trail",
    "American Humour Trail",
    "After Dark Map",
]


GENERAL_SUBJECTS = [
    "calendar",
    "coffee",
    "laundry basket",
    "weather app",
    "delivery driver",
    "shopping cart",
    "gym membership",
    "hotel room",
    "queue",
    "neighbour",
    "family group chat",
    "train announcement",
    "kitchen drawer",
    "alarm clock",
    "appointment form",
]

WORK_SUBJECTS = [
    "meeting",
    "manager",
    "deadline",
    "spreadsheet",
    "email thread",
    "Slack notification",
    "performance review",
    "job interview",
    "customer support script",
    "corporate strategy deck",
    "HR training module",
    "remote stand-up",
]

TECH_SUBJECTS = [
    "software update",
    "password manager",
    "algorithm",
    "AI assistant",
    "group chat",
    "privacy policy",
    "online comment",
    "old forum",
    "tech support ticket",
    "social media feed",
    "cloud dashboard",
    "notification badge",
]

ENGINEERING_SUBJECTS = [
    "compiler",
    "debugger",
    "race condition",
    "cache",
    "microcontroller",
    "oscilloscope",
    "breadboard",
    "datasheet",
    "pull request",
    "PCB",
    "control loop",
    "sensor",
    "serial log",
    "unit test",
    "Fourier transform",
    "group project",
]

RELATIONSHIP_SUBJECTS = [
    "dating profile",
    "first date",
    "text message",
    "compliment",
    "argument",
    "friendship",
    "family dinner",
    "breakup speech",
    "read receipt",
    "anniversary reminder",
]

LANGUAGE_SUBJECTS = [
    "idiom",
    "pun",
    "grammar rule",
    "ambiguous sign",
    "translation app",
    "homophone",
    "literal meaning",
    "misheard phrase",
    "polite insult",
    "small print",
]

REGIONAL_SUBJECTS = [
    "British apology",
    "American enthusiasm",
    "Australian understatement",
    "Canadian politeness",
    "Irish story",
    "regional accent",
    "class marker",
    "global English phrase",
]

AFTER_DARK_SUBJECTS = [
    "cynical thought",
    "bad decision",
    "rude comeback",
    "taboo dinner topic",
    "adult situation",
    "chaotic comment section",
    "political promise",
    "dark joke",
    "bad taste explanation",
    "late-night group chat",
]


TITLE_SUBJECTS = {
    "Commuting & Public Transport": ["delayed train", "bus timetable", "platform announcement", "ticket gate", "empty seat", "rush hour", "commuter face", "replacement bus", "train app", "last-minute platform change"],
    "Food & Restaurants": ["menu", "waiter", "reservation", "overpriced salad", "dessert menu", "coffee order", "restaurant bill", "tasting menu", "takeaway bag", "table for two"],
    "Shopping & Money": ["discount sign", "shopping cart", "receipt", "budget", "refund policy", "loyalty card", "self-checkout", "bank app", "sale rack", "subscription"],
    "Health & Fitness": ["gym membership", "step counter", "protein shake", "doctor appointment", "running shoes", "fitness app", "stretching routine", "healthy snack", "weighing scale", "sleep tracker"],
    "Weather & Small Talk": ["weather app", "umbrella", "small talk", "heatwave", "forecast", "rain cloud", "office weather chat", "cold morning", "sunny lie", "wind warning"],
    "Home & Chores": ["laundry basket", "dishwasher", "vacuum cleaner", "junk drawer", "flat-pack shelf", "bin day", "cleaning plan", "lost sock", "kitchen sponge", "maintenance request"],
    "Family & Neighbours": ["family group chat", "neighbour's drill", "holiday dinner", "uncle's advice", "parental voicemail", "shared fence", "birthday reminder", "cousin update", "family rumour", "front-door parcel"],
    "Travel & Hotels": ["hotel room", "boarding pass", "passport photo", "airport queue", "tiny shampoo", "tour guide", "luggage carousel", "delayed flight", "hotel breakfast", "map app"],
    "Queues, Forms, and Appointments": ["queue number", "appointment window", "online form", "waiting room", "customer desk", "identity check", "terms checkbox", "reference number", "public-service website", "clipboard"],
    "Sleep & Morning Routines": ["alarm clock", "snooze button", "morning brain", "coffee mug", "bedside charger", "dream logic", "early meeting", "blanket negotiation", "weekday sunrise", "sleep debt"],
    "Everyday Irritations": ["slow elevator", "missing charger", "stuck zipper", "low battery", "wrong drawer", "tiny typo", "door handle", "parking ticket", "parcel tracking", "mysterious beep"],
    "Meetings": ["meeting agenda", "calendar invite", "action item", "status update", "mute button", "screen share", "icebreaker", "follow-up meeting", "decision log", "conference room"],
    "Email and Slack": ["email thread", "Slack ping", "reply-all", "urgent subject line", "status emoji", "read receipt", "draft folder", "notification badge", "polite opener", "thread summary"],
    "Office Politics": ["office alliance", "shared kitchen", "promotion rumour", "desk move", "budget meeting", "project credit", "quiet resentment", "printer queue", "team lunch", "strategic silence"],
    "Managers and Deadlines": ["deadline", "scope change", "manager's optimism", "timeline", "estimate", "roadmap", "priority shift", "status report", "quick win", "stretch goal"],
    "HR and Corporate Language": ["HR module", "values poster", "synergy", "wellness email", "mandatory fun", "feedback sandwich", "policy update", "corporate town hall", "learning opportunity", "culture deck"],
    "Remote Work": ["Zoom square", "home office", "camera-off nod", "Wi-Fi glitch", "virtual background", "remote stand-up", "delivery interruption", "timezone math", "meeting link", "desk chair"],
    "Job Interviews": ["interview question", "resume bullet", "salary range", "whiteboard task", "culture fit", "recruiter call", "technical screen", "weakness question", "portfolio project", "thank-you email"],
    "Customer Support": ["support ticket", "hold music", "chatbot", "case number", "escalation", "scripted empathy", "troubleshooting step", "refund request", "FAQ page", "status page"],
    "Technology & Software": ["software update", "loading spinner", "settings menu", "crash report", "release note", "dark mode", "sync error", "cloud backup", "beta feature", "progress bar"],
    "Internet & Meme Culture": ["meme caption", "POV format", "old meme", "comment thread", "reaction image", "viral post", "ratio", "main character moment", "template joke", "ironic overstatement"],
    "Social Media Behaviour": ["timeline", "like button", "influencer apology", "profile picture", "doomscroll", "unfollow button", "private story", "algorithmic feed", "comment war", "viral confession"],
    "Group Chats": ["group chat", "typing indicator", "voice note", "inside joke", "message reaction", "silent member", "chat rename", "sticker reply", "late reply", "pinned message"],
    "Algorithms Know Too Much": ["recommendation engine", "ad tracker", "search history", "watch next button", "personalized feed", "prediction model", "shopping suggestion", "mood-targeted ad", "data profile", "algorithmic suspicion"],
    "AI Assistants": ["chatbot", "prompt", "model answer", "hallucination", "safety refusal", "context window", "autocomplete", "AI summary", "robot confidence", "token budget"],
    "Privacy and Passwords": ["password reset", "two-factor code", "privacy policy", "cookie banner", "security question", "data breach email", "password manager", "incognito tab", "permission dialog", "terms of service"],
    "Online Comments": ["comment section", "thread reply", "bad-faith question", "moderator note", "anonymous user", "quote tweet", "argument chain", "pinned comment", "downvote", "edited reply"],
    "Old Internet vs New Internet": ["forum signature", "blogroll", "dial-up memory", "old username", "status message", "web ring", "new app", "algorithmic feed", "ancient meme", "profile song"],
    "Tech Support": ["support ticket", "restart instruction", "cable check", "error code", "remote session", "user report", "known issue", "status page", "temporary workaround", "log file"],
    "Computer Science": ["recursion", "compiler", "type system", "cache", "binary tree", "hash table", "state machine", "proof", "runtime", "abstraction"],
    "Programming and Debugging": ["debugger", "temporary variable", "race condition", "unit test", "stack trace", "log line", "breakpoint", "null reference", "merge conflict", "off-by-one error"],
    "Algorithms and Data Structures": ["sorting algorithm", "big-O", "linked list", "heap", "graph traversal", "dynamic programming", "hash map", "queue", "binary search", "recursion depth"],
    "AI and Machine Learning": ["training set", "overfitting", "loss curve", "model evaluation", "prompt", "embedding", "dataset split", "benchmark", "gradient", "confident model"],
    "Software Engineering Culture": ["code review", "pull request", "legacy system", "ticket", "deployment", "incident report", "technical debt", "refactor", "requirements meeting", "architecture diagram"],
    "Hardware and Electronics": ["PCB", "solder joint", "breadboard", "connector", "power rail", "component drawer", "datasheet", "blue smoke", "multimeter", "prototype board"],
    "Electrical Engineering": ["ground loop", "impedance", "oscilloscope", "filter", "signal noise", "power supply", "capacitor", "control loop", "frequency response", "probe compensation"],
    "Embedded Systems and Microcontrollers": ["microcontroller", "interrupt", "firmware", "serial log", "watchdog timer", "GPIO pin", "bootloader", "real-time bug", "UART cable", "memory limit"],
    "Circuits, Signals, and Control": ["feedback loop", "step response", "transfer function", "noise floor", "op-amp", "phase margin", "sampling rate", "low-pass filter", "control system", "signal chain"],
    "Labs, Prototypes, and Test Equipment": ["lab bench", "oscilloscope probe", "prototype", "test jig", "bench supply", "banana lead", "safety notice", "calibration sticker", "whiteboard derivation", "demo day"],
    "Maths for Engineers": ["approximation", "matrix", "integral", "Fourier transform", "Laplace transform", "minus sign", "boundary condition", "unit conversion", "sign convention", "proof by inspection"],
    "Engineering Project Life": ["requirements", "prototype", "design review", "risk register", "demo", "late change", "test plan", "budget constraint", "version two", "lessons learned"],
    "Academic Engineering Humour": ["lab report", "group project", "exam question", "office hours", "research poster", "citation", "assignment deadline", "proof", "tutorial sheet", "grading rubric"],
    "Dating Apps": ["profile bio", "match", "opening line", "red flag", "photo choice", "bio prompt", "ghosting", "first message", "swipe", "dating algorithm"],
    "First Dates": ["awkward silence", "restaurant choice", "small talk", "second drink", "bill split", "first impression", "nervous joke", "shared dessert", "exit plan", "goodnight text"],
    "Couples and Arguments": ["dishwasher argument", "tone", "old grievance", "shared calendar", "apology", "silent treatment", "thermostat", "weekend plan", "tiny habit", "peace offering"],
    "Friendship Banter": ["inside joke", "group plan", "brutal honesty", "friendly insult", "old story", "birthday roast", "borrowed charger", "late arrival", "shared snack", "bad advice"],
    "Texting and Miscommunication": ["read receipt", "typing bubble", "emoji choice", "voice note", "late reply", "period at the end", "autocorrect", "one-word answer", "screenshot", "message draft"],
    "Family Expectations": ["family dinner", "career question", "holiday plan", "parental advice", "cousin comparison", "wedding question", "phone call", "family rumour", "gift choice", "Sunday visit"],
    "Compliments and Insults": ["backhanded compliment", "polite insult", "nice shirt", "honest opinion", "soft criticism", "friendly roast", "public praise", "private comment", "tone", "facial expression"],
    "Breakups and Moving On": ["closure text", "shared playlist", "returned hoodie", "old photo", "moving on", "mutual friend", "last message", "memory box", "new haircut", "unfollow button"],
    "Puns and Wordplay": ["pun", "homophone", "word ladder", "rhyming accident", "dictionary", "compound word", "double meaning", "sound-alike", "bad pun", "groan"],
    "Idioms Gone Wrong": ["idiom", "silver lining", "elephant in the room", "piece of cake", "break a leg", "cold feet", "spill the beans", "under the weather", "hit the books", "call it a day"],
    "Literal Meanings": ["literal meaning", "watch your step", "take a seat", "hold your horses", "on the house", "sharp mind", "light reading", "hard copy", "open secret", "small fortune"],
    "Misheard English": ["misheard phrase", "song lyric", "fast speaker", "accent", "subtitles", "phone call", "coffee order", "airport announcement", "conference audio", "auto-caption"],
    "Grammar Pedantry": ["semicolon", "comma", "passive voice", "split infinitive", "apostrophe", "style guide", "plural", "tense", "modifier", "grammar correction"],
    "Polite Insults": ["with respect", "interesting choice", "brave decision", "not ideal", "room for improvement", "thanks for sharing", "bold strategy", "creative solution", "not my first choice", "noted"],
    "Ambiguous Signs": ["ambiguous sign", "wet floor", "slow children", "private road", "free parking", "watch repair", "open daily", "fresh fish", "employees only", "no standing"],
    "Translation Trouble": ["translation app", "literal translation", "menu translation", "subtitle", "false friend", "tourist phrasebook", "machine translation", "local idiom", "pronunciation guide", "dictionary"],
    "British Dry Humour": ["not ideal", "quite good", "brave choice", "minor disaster", "weather complaint", "tea comment", "queue", "polite apology", "understatement", "pub story"],
    "American Casual Humour": ["big energy", "small talk", "optimistic plan", "drive-through", "office enthusiasm", "sales pitch", "road trip", "friendly stranger", "sports metaphor", "confidence"],
    "Australian Casual Humour": ["no worries", "barbecue", "weather warning", "casual insult", "long drive", "beach plan", "worksite joke", "mate", "heat", "understatement"],
    "Canadian Politeness": ["sorry", "snow shovel", "neighbour", "polite complaint", "hockey reference", "queue", "weather apology", "friendly warning", "maple joke", "civil disagreement"],
    "Irish Storytelling": ["long story", "pub anecdote", "cousin", "small village", "turn of phrase", "unexpected ending", "family rumour", "local character", "generous exaggeration", "side quest"],
    "Regional Stereotype Mechanics": ["stereotype", "accent joke", "local habit", "weather identity", "food preference", "driving style", "regional phrase", "class marker", "tourist assumption", "local pride"],
    "Class and Accent Humour": ["accent", "class signal", "school tie", "fancy word", "dropped consonant", "dinner table", "postcode", "polite vowel", "status anxiety", "pronunciation"],
    "Global English Confusions": ["global English phrase", "local idiom", "mixed accent", "international meeting", "translation choice", "shared vocabulary", "different meaning", "airport English", "expat joke", "subtitle"],
    "One-Liners": ["coffee", "calendar", "software update", "deadline", "weather", "gym plan", "group chat", "parking ticket", "alarm clock", "meeting"],
    "Dialogue Jokes": ["waiter", "manager", "debugger", "date", "support agent", "teacher", "friend", "chatbot", "neighbour", "doctor"],
    "Story Jokes": ["short story", "long explanation", "unexpected ending", "office anecdote", "travel mishap", "lab demo", "family dinner", "online argument", "queue", "presentation"],
    "Anti-Jokes": ["flat punchline", "obvious answer", "literal ending", "failed setup", "overbuilt premise", "quiet ending", "realistic outcome", "no twist", "simple fact", "disappointed expectation"],
    "Comebacks & Banter": ["late comeback", "friendly roast", "sharp reply", "office banter", "group chat", "polite insult", "bad advice", "confident answer", "dry response", "tiny victory"],
    "Observational Bits": ["shopping cart", "airport queue", "meeting", "coffee shop", "weather app", "software update", "family dinner", "gym", "public transport", "receipt"],
    "Wholesome Humour": ["kind stranger", "small victory", "shared snack", "dog photo", "thank-you note", "quiet support", "good coffee", "helpful neighbour", "soft joke", "tiny celebration"],
    "Dry and Deadpan": ["flat tone", "quiet disaster", "mild comment", "straight face", "unhelpful fact", "calm complaint", "small catastrophe", "polite sentence", "unmoved witness", "excellent restraint"],
    "Absurd and Surreal": ["talking fridge", "philosophical toaster", "moon invoice", "sentient umbrella", "dream logic", "tiny courtroom", "cloud with opinions", "time-travelling spoon", "dramatic houseplant", "bureaucratic ghost"],
    "Mildly Dark Humour": ["bad news", "existential calendar", "medical form", "grim joke", "late bill", "small doom", "unhelpful optimism", "dark thought", "cheerful warning", "tiny crisis"],
    "Sarcastic but Friendly": ["friendly sarcasm", "warm insult", "supportive eye roll", "teasing compliment", "gentle roast", "shared complaint", "mock applause", "kindly suspicious look", "playful warning", "soft betrayal"],
    "Cringe and Awkward": ["awkward silence", "wrong name", "bad handshake", "forced laugh", "mistimed joke", "public typo", "overexplained comment", "elevator chat", "wrong wave", "unread room"],
    "Comfortably Cynical": ["cynical calendar", "low expectation", "realistic plan", "tired optimism", "small disappointment", "adult admin", "quiet resignation", "monthly bill", "familiar problem", "practical despair"],
    "Dark Humour": ["existential thought", "therapist joke", "bad news", "grim calendar", "emotional invoice", "tiny doom", "black comedy", "unhelpful hope", "memento mori reminder", "cheerful disaster"],
    "Crude & Rude": ["rude comeback", "bathroom joke", "bad manners", "blunt reply", "gross detail", "uncensored thought", "public nuisance", "too-honest friend", "crude metaphor", "shameless excuse"],
    "Sexual Humour": ["flirty text", "awkward innuendo", "suggestive compliment", "adult misunderstanding", "bedroom joke", "double entendre", "dating tension", "too-confident wink", "romantic plan", "private joke"],
    "Political & Taboo": ["campaign promise", "public scandal", "taboo dinner topic", "press conference", "policy slogan", "committee meeting", "voter mood", "bureaucratic excuse", "official denial", "forbidden opinion"],
    "Mean Comebacks": ["sharp comeback", "brutal reply", "cold observation", "rude truth", "public roast", "tiny insult", "social ambush", "well-timed pause", "hostile compliment", "surgical sentence"],
    "Offensive But Common Online Patterns": ["ragebait", "bad-faith reply", "edgy comment", "ironic cruelty", "quote-tweet pile-on", "terminally online take", "attention trap", "fake apology", "comment war", "context collapse"],
    "Internet Chaos": ["late-night comment thread", "viral argument", "unhinged reply", "group chat meltdown", "mod note", "ratio attempt", "fake screenshot", "meme pile", "algorithmic panic", "thread derailment"],
    "Cynical Work Jokes": ["burnout joke", "corporate denial", "deadline threat", "managerial optimism", "mandatory smile", "office despair", "budget cut", "strategic nonsense", "calendar ambush", "performance theatre"],
    "Awkward Adult Situations": ["adult admin", "tax form", "doctor question", "rent conversation", "quiet panic", "social obligation", "landlord email", "wedding table", "medical waiting room", "responsible decision"],
    "Bad Taste Explained": ["bad taste joke", "wrong moment", "dark punchline", "taboo premise", "nervous laugh", "social risk", "unsafe topic", "guilty chuckle", "line crossed", "regretful wit"],
}


TONE_BY_FOLDER = {
    "01 Everyday Life": ["Deadpan", "Understatement", "Social Awkwardness", "Escalation"],
    "02 Work & Office": ["Deadpan", "Sarcasm & Irony", "The Unsaid Part", "Understatement"],
    "03 Tech & Internet": ["Misdirection", "Deadpan", "Escalation", "Incongruity"],
    "04 Engineering & CS": ["Debugging", "Deadpan", "The Unsaid Part", "Understatement"],
    "05 Relationships": ["Social Awkwardness", "The Unsaid Part", "Misdirection", "Understatement"],
    "06 Language & Wordplay": ["Double Meanings", "Puns & Homophones", "Literal-Mindedness", "Misdirection"],
    "07 Regional Humour": ["Understatement", "Deadpan", "Sarcasm & Irony", "Incongruity"],
    "08 Forms": ["Rule of Three", "Anti-Jokes", "Misdirection", "Callback"],
    "09 Mood": ["Deadpan", "Incongruity", "Understatement", "Social Awkwardness"],
    "80 After Dark": ["Sarcasm & Irony", "Deadpan", "The Unsaid Part", "Escalation"],
}


@dataclass
class NoteSpec:
    folder: str
    filename: str
    title: str
    count: int
    subjects: list[str]
    rating: str = "mixed"
    tags: list[str] = field(default_factory=list)
    related: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def path(self) -> Path:
        return ROOT / self.folder / self.filename

    @property
    def link_target(self) -> str:
        return f"{self.folder}/{self.filename[:-3]}"

    @property
    def cluster(self) -> str:
        if self.folder.startswith("80 After Dark"):
            return "80 After Dark"
        return self.folder.split("/")[-1]


@dataclass
class JokeRecord:
    note: NoteSpec
    title: str
    block_id: str
    mechanisms: list[str]
    culture: str
    rating: str
    form: str
    mood: str

    @property
    def link(self) -> str:
        label = f"{self.note.title} - {self.title}"
        return f"[[{self.note.link_target}#^{self.block_id}|{label}]]"


def slugify(value: str) -> str:
    value = value.lower()
    value = value.replace("&", "and")
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def q(value: str) -> str:
    return '"' + value.replace('"', '\\"') + '"'


def wiki(name: str) -> str:
    return f"[[{name}]]"


def spread(items: list, limit: int) -> list:
    if len(items) <= limit:
        return list(items)
    if limit <= 0:
        return []
    step = len(items) / limit
    return [items[int(i * step)] for i in range(limit)]


def subjects_for(title: str, fallback: list[str]) -> list[str]:
    return TITLE_SUBJECTS.get(title, fallback)


def topic_link(note: NoteSpec) -> str:
    return f"[[{note.link_target}|{note.title}]]"


def frontmatter(title: str, rating: str, tags: list[str], related: list[str], warnings: list[str] | None = None) -> str:
    lines = ["---", f"title: {q(title)}", f"rating: {rating}", "tags:"]
    for tag in tags:
        lines.append(f"  - {tag}")
    if warnings:
        lines.append("content_warnings:")
        for warning in warnings:
            lines.append(f"  - {warning}")
    lines.append("related:")
    for item in related:
        lines.append(f"  - {q(item)}")
    lines.append("---")
    return "\n".join(lines) + "\n\n"


def make_specs() -> list[NoteSpec]:
    specs: list[NoteSpec] = []

    def add(folder: str, filename: str, title: str, count: int, subjects: list[str], rating: str = "mixed", related=None, warnings=None):
        cluster_tag = slugify(folder.split("/")[-1])
        tags = [f"jokes/{cluster_tag}", "english/humour"]
        specs.append(
            NoteSpec(
                folder=folder,
                filename=filename,
                title=title,
                count=count,
                subjects=subjects_for(title, subjects),
                rating=rating,
                tags=tags,
                related=related or [],
                warnings=warnings or [],
            )
        )

    for title, count in [
        ("Commuting & Public Transport", 25),
        ("Food & Restaurants", 25),
        ("Shopping & Money", 25),
        ("Health & Fitness", 25),
        ("Weather & Small Talk", 25),
        ("Home & Chores", 25),
        ("Family & Neighbours", 25),
        ("Travel & Hotels", 25),
        ("Queues, Forms, and Appointments", 25),
        ("Sleep & Morning Routines", 25),
        ("Everyday Irritations", 25),
    ]:
        add("10 Anthology/01 Everyday Life", f"{title}.md", title, count, GENERAL_SUBJECTS, "mixed", ["[[Complaining as Bonding]]", "[[Deadpan]]"])

    for title in [
        "Meetings",
        "Email and Slack",
        "Office Politics",
        "Managers and Deadlines",
        "HR and Corporate Language",
        "Remote Work",
        "Job Interviews",
        "Customer Support",
    ]:
        add("10 Anthology/02 Work & Office", f"{title}.md", title, 27, WORK_SUBJECTS, "mixed", ["[[Workplace Small Talk]]", "[[The Unsaid Part]]"])

    for title in [
        "Technology & Software",
        "Internet & Meme Culture",
        "Social Media Behaviour",
        "Group Chats",
        "Algorithms Know Too Much",
        "AI Assistants",
        "Privacy and Passwords",
        "Online Comments",
        "Old Internet vs New Internet",
        "Tech Support",
    ]:
        add("10 Anthology/03 Tech & Internet", f"{title}.md", title, 27, TECH_SUBJECTS, "mixed", ["[[Meme Literacy]]", "[[Internet Generations]]"])

    for title in [
        "Computer Science",
        "Programming and Debugging",
        "Algorithms and Data Structures",
        "AI and Machine Learning",
        "Software Engineering Culture",
        "Hardware and Electronics",
        "Electrical Engineering",
        "Embedded Systems and Microcontrollers",
        "Circuits, Signals, and Control",
        "Labs, Prototypes, and Test Equipment",
        "Maths for Engineers",
        "Engineering Project Life",
        "Academic Engineering Humour",
    ]:
        add("10 Anthology/04 Engineering & CS", f"{title}.md", title, 29, ENGINEERING_SUBJECTS, "mixed", ["[[Technical Project Culture]]", "[[Engineering Communication]]", "[[Debugging]]"])

    for title in [
        "Dating Apps",
        "First Dates",
        "Couples and Arguments",
        "Friendship Banter",
        "Texting and Miscommunication",
        "Family Expectations",
        "Compliments and Insults",
        "Breakups and Moving On",
    ]:
        add("10 Anthology/05 Relationships", f"{title}.md", title, 25, RELATIONSHIP_SUBJECTS, "adult", ["[[Dating App Humour]]", "[[Politeness and Insults]]"])

    for title in [
        "Puns and Wordplay",
        "Idioms Gone Wrong",
        "Literal Meanings",
        "Misheard English",
        "Grammar Pedantry",
        "Polite Insults",
        "Ambiguous Signs",
        "Translation Trouble",
    ]:
        add("10 Anthology/06 Language & Wordplay", f"{title}.md", title, 25, LANGUAGE_SUBJECTS, "clean", ["[[Double Meanings]]", "[[Literal-Mindedness]]"])

    for title in [
        "British Dry Humour",
        "American Casual Humour",
        "Australian Casual Humour",
        "Canadian Politeness",
        "Irish Storytelling",
        "Regional Stereotype Mechanics",
        "Class and Accent Humour",
        "Global English Confusions",
    ]:
        add("10 Anthology/07 Regional Humour", f"{title}.md", title, 22, REGIONAL_SUBJECTS, "mixed", ["[[British vs American Tone]]", "[[American Optimism vs British Pessimism]]"])

    for title, count in [
        ("One-Liners", 32),
        ("Dialogue Jokes", 32),
        ("Story Jokes", 30),
        ("Anti-Jokes", 28),
        ("Comebacks & Banter", 30),
        ("Observational Bits", 30),
    ]:
        add("10 Anthology/08 Forms", f"{title}.md", title, count, GENERAL_SUBJECTS + WORK_SUBJECTS + TECH_SUBJECTS, "mixed", ["[[Rule of Three]]", "[[Misdirection]]"])

    for title in [
        "Wholesome Humour",
        "Dry and Deadpan",
        "Absurd and Surreal",
        "Mildly Dark Humour",
        "Sarcastic but Friendly",
        "Cringe and Awkward",
        "Comfortably Cynical",
    ]:
        add("10 Anthology/09 Mood", f"{title}.md", title, 25, GENERAL_SUBJECTS + RELATIONSHIP_SUBJECTS + WORK_SUBJECTS, "mixed", ["[[Deadpan]]", "[[Social Awkwardness]]"])

    after = [
        ("Dark Humour", 24, ["dark"]),
        ("Crude & Rude", 24, ["crude", "rude"]),
        ("Sexual Humour", 22, ["sexual-reference", "adult"]),
        ("Political & Taboo", 22, ["politics", "taboo"]),
        ("Mean Comebacks", 24, ["rude", "mean"]),
        ("Offensive But Common Online Patterns", 22, ["crude", "online", "taboo"]),
        ("Internet Chaos", 24, ["crude", "online"]),
        ("Cynical Work Jokes", 24, ["workplace", "cynical"]),
        ("Awkward Adult Situations", 22, ["adult", "awkward"]),
        ("Bad Taste Explained", 22, ["dark", "taboo"]),
    ]
    for title, count, warnings in after:
        add("80 After Dark", f"{title}.md", title, count, AFTER_DARK_SUBJECTS, "after-dark", ["[[After Dark Map]]", "[[Rating System]]"], warnings)

    return specs


def note_subject(note: NoteSpec, i: int) -> str:
    return note.subjects[i % len(note.subjects)]


def choose_mechanisms(note: NoteSpec, i: int) -> list[str]:
    candidates = TONE_BY_FOLDER.get(note.cluster, ["Misdirection", "Deadpan", "Understatement"])
    first = candidates[i % len(candidates)]
    second = candidates[(i + 2) % len(candidates)]
    if second == first:
        second = "Misdirection"
    return [first, second]


def choose_culture(note: NoteSpec, i: int) -> str:
    if "Engineering & CS" in note.folder:
        return ["Technical Project Culture", "Engineering Communication", "Why Native Speakers Find This Funny"][i % 3]
    if "Tech & Internet" in note.folder:
        return ["Meme Literacy", "Internet Generations", "Why Native Speakers Find This Funny"][i % 3]
    if "Work & Office" in note.folder:
        return ["Workplace Small Talk", "Politeness and Insults", "Complaining as Bonding"][i % 3]
    if "Relationships" in note.folder:
        return ["Dating App Humour", "Politeness and Insults", "Self-Deprecation"][i % 3]
    if "Language" in note.folder:
        return ["Why Native Speakers Find This Funny", "Politeness and Insults", "British vs American Tone"][i % 3]
    if "Regional" in note.folder:
        return ["British vs American Tone", "American Optimism vs British Pessimism", "Complaining as Bonding"][i % 3]
    if "After Dark" in note.folder:
        return ["Politeness and Insults", "Internet Generations", "Why Native Speakers Find This Funny"][i % 3]
    return ["Complaining as Bonding", "Self-Deprecation", "Why Native Speakers Find This Funny"][i % 3]


def make_title(subject: str, note: NoteSpec, i: int) -> str:
    subject_title = subject.title().replace("'S", "'s").replace("Pcb", "PCB").replace("Ai", "AI").replace("Cs", "CS")
    title_bits = [
        "The Honest " + subject_title,
        subject_title + " With Confidence",
        "A Small Problem",
        "The Polite Version",
        "Two Modes",
        "A Useful Warning",
        "The Real Requirement",
        "Unexpected Documentation",
        "The Quiet Disaster",
        "A Familiar Pattern",
        "The Official Explanation",
        "Almost Helpful",
    ]
    return title_bits[i % len(title_bits)]


def make_joke_text(note: NoteSpec, subject: str, i: int) -> tuple[str, str, str, str]:
    context = note.title.lower()
    form = ["one-liner", "dialogue", "observation", "caption"][i % 4]
    mood = ["dry", "wry", "absurd", "awkward", "cynical"][i % 5]

    if note.rating == "after-dark":
        patterns = [
            f"> I asked the {subject} for a fresh start.\n> It said, \"Sure. Same consequences, cleaner font.\"",
            f"> The {subject} did not ruin my evening.\n> It merely provided the evidence.",
            f"> My therapist asked why I keep joking about the {subject}.\n> I said, \"Because billing by the hour gives tragedy a punchline.\"",
            f"> The {subject} promised honesty.\n> That was the first red flag with excellent posture.",
            f"> I tried to be the bigger person.\n> The {subject} asked if that came with a refund policy.",
            f"> The {subject} called it \"adult communication.\"\n> I called it arguing with better vocabulary.",
            f"> The apology was sincere.\n> Not effective, but beautifully formatted.",
            f"> The {subject} said, \"No offence.\"\n> I admired the ambition of starting with a lie.",
        ]
    elif "Engineering & CS" in note.folder:
        patterns = [
            f"> The {subject} worked perfectly until someone observed it.\n> At that point it became a research project.",
            f"> I labelled the {subject} `temporary`.\n> It is now older than two project managers.",
            f"> The {subject} did not fail.\n> It produced a very specific educational waveform.",
            f"> Our {subject} passed every test except the one called reality.",
            f"> The datasheet said \"typical.\"\n> The lab said \"adorable.\"",
            f"> We fixed the {subject} by adding a comment.\n> Not to the design. To our expectations.",
            f"> The {subject} has two states: working, and waiting for me to say it is working.",
            f"> I asked the oscilloscope for the truth.\n> It gave me noise with confidence.",
        ]
    elif "Tech & Internet" in note.folder:
        patterns = [
            f"> The {subject} asked if I wanted a better experience.\n> I said, \"I wanted the original experience to stop getting worse.\"",
            f"> My password manager said my password was weak.\n> So was I, after the third reset email.",
            f"> The algorithm knows me so well it recommends problems I have not developed yet.",
            f"> The app said, \"This will only take a moment.\"\n> That moment now has a LinkedIn profile.",
            f"> The comment section restored my faith in silence.",
            f"> I posted a question online.\n> Six people corrected the premise, nobody answered it, and one person started a podcast.",
            f"> The {subject} is free.\n> I pay with attention, privacy, and one tiny piece of my soul per update.",
            f"> The group chat solved the problem by changing the subject aggressively.",
        ]
    elif "Work & Office" in note.folder:
        patterns = [
            f"> The {subject} was optional.\n> That means mandatory, but with a nicer calendar invite.",
            f"> My manager said, \"Think outside the box.\"\n> Then asked me to use the approved box template.",
            f"> The meeting had no agenda.\n> It still found a way to run over.",
            f"> The email began with \"Just checking in.\"\n> No one has ever checked in with that much threat.",
            f"> We aligned on the strategy.\n> Nobody agreed, but the verb did a lot of overtime.",
            f"> The deadline moved closer out of professional curiosity.",
            f"> HR called it a learning opportunity.\n> My calendar called it a hostage situation with snacks.",
            f"> The {subject} was escalated.\n> It went from nobody knowing to everyone replying.",
        ]
    elif "Relationships" in note.folder:
        patterns = [
            f"> The {subject} said, \"I'm fine.\"\n> English has many beautiful phrases, but few carry that much weather.",
            f"> My dating profile says I love communication.\n> It does not mention my hobby of drafting replies for three business days.",
            f"> We agreed to be honest.\n> Then both immediately opened with the edited version.",
            f"> The read receipt was tiny.\n> Its emotional footprint was industrial.",
            f"> I gave a compliment so careful it arrived wearing a helmet.",
            f"> The argument ended peacefully.\n> By which I mean both sides saved material for later.",
            f"> The {subject} wanted closure.\n> I offered a bullet-point summary and made it worse.",
            f"> We had chemistry.\n> Unfortunately it was the kind with warning labels.",
        ]
    elif "Language" in note.folder:
        patterns = [
            f"> English borrowed the {subject}, changed the pronunciation, and now acts surprised nobody trusts it.",
            f"> I took the idiom literally.\n> The idiom filed a complaint.",
            f"> The sign said \"Watch your step.\"\n> I did. It was still disappointing.",
            f"> A pun walked into a sentence.\n> The sentence asked it to leave through the groan exit.",
            f"> The grammar rule has exceptions.\n> The exceptions have cousins.",
            f"> My translation app said it was \"technically correct.\"\n> That is where language goes to hide a body.",
            f"> The {subject} had two meanings.\n> Naturally, English chose both and charged rent.",
            f"> The polite insult arrived so softly I thanked it before understanding.",
        ]
    elif "Regional" in note.folder:
        patterns = [
            f"> The {subject} sounded friendly.\n> That was my first mistake.",
            f"> In one country, \"interesting\" means interesting.\n> In another, it means the project is already dead.",
            f"> The apology was so polite I did not notice it was a complaint.",
            f"> The accent did not change the meaning.\n> It just made the sarcasm better dressed.",
            f"> The {subject} used understatement the way other people use punctuation.",
            f"> They called the disaster \"not ideal.\"\n> The building respected the restraint and continued burning metaphorically.",
            f"> The joke travelled well.\n> The punchline needed subtitles and emotional support.",
            f"> The regional phrase meant \"fine.\"\n> It was not fine. That was the whole phrase.",
        ]
    elif "Forms" in note.folder:
        patterns = [
            f"> Setup: the {subject} was broken.\n> Punchline: it was working exactly as designed.",
            f"> I came, I saw, I checked the manual.\n> The manual came, saw me, and gave up.",
            f"> Knock knock.\n> Who's there?\n> The {subject}.\n> The {subject} who?\n> Exactly. That was the support ticket.",
            f"> A joke needs timing, confidence, and a third thing I will remember after sending.",
            f"> The {subject} walked into a bar.\n> The bartender said, \"We don't serve metaphors that obvious.\"",
            f"> Here is an anti-joke: the {subject} failed.\n> That was it. We all expected more from the incident report.",
            f"> My comeback was perfect.\n> It arrived four hours after the conversation achieved citizenship.",
            f"> Observational comedy is noticing the {subject} and then refusing to let it leave quietly.",
        ]
    elif "Mood" in note.folder:
        patterns = [
            f"> The {subject} tried its best.\n> Unfortunately, so did the problem.",
            f"> I am not saying the {subject} is cursed.\n> I am saying it has a consistent aesthetic.",
            f"> The room went quiet.\n> My confidence took that as a formal invitation to leave.",
            f"> The {subject} smiled like it knew the punchline was structural.",
            f"> I made peace with the situation.\n> The situation asked for that in writing.",
            f"> The joke was wholesome until reality asked a follow-up question.",
            f"> The {subject} did not make me cynical.\n> It just provided a syllabus.",
            f"> The awkward silence was not empty.\n> It was loading.",
        ]
    else:
        patterns = [
            f"> The {subject} said it would only take five minutes.\n> It meant five minutes from a more optimistic universe.",
            f"> I tried to be spontaneous.\n> My calendar asked for a written proposal.",
            f"> The {subject} did not solve the problem.\n> It made the problem more organized.",
            f"> I bought the sensible option.\n> It immediately developed expensive opinions.",
            f"> The instructions were simple.\n> I respected them by misunderstanding confidently.",
            f"> The {subject} was fine yesterday.\n> Yesterday has declined to comment.",
            f"> I wanted a quiet day.\n> The universe sent a calendar invite titled \"Quick thing.\"",
            f"> The {subject} is not annoying.\n> It is a small leadership challenge.",
        ]

    text = patterns[i % len(patterns)]
    return text, form, mood, patterns[i % len(patterns)].split("\n")[0].strip("> ")


def explanation(mechanisms: list[str], subject: str, note: NoteSpec) -> str:
    primary = mechanisms[0]
    if primary == "Debugging":
        return f"The joke treats {subject} like a technical mystery with human timing. That makes the frustration familiar without needing a long explanation."
    if primary == "Misdirection":
        return f"The setup points toward a normal complaint about {subject}, then the punchline shifts into a more absurd interpretation."
    if primary == "Understatement":
        return f"The humour comes from describing a large annoyance around {subject} with deliberately calm language."
    if primary == "Deadpan":
        return f"The line stays emotionally flat while the situation around {subject} is clearly unreasonable."
    if primary == "The Unsaid Part":
        return f"The joke leaves the harshest thought implied. The reader has to supply the socially dangerous part."
    if primary == "Double Meanings":
        return f"The joke leans on a phrase that can be read in more than one way, which makes the punchline feel like a trapdoor."
    if primary == "Puns & Homophones":
        return f"The pleasure is in the word-shape: the sentence makes language itself part of the joke."
    if primary == "Social Awkwardness":
        return f"The situation is small, but the social discomfort is treated like a major event."
    if primary == "Sarcasm & Irony":
        return f"The speaker says something controlled while the real attitude is sharper underneath."
    if primary == "Escalation":
        return f"The joke starts with an ordinary problem and makes it grow until the scale becomes silly."
    return f"The joke works by making {subject} behave slightly outside its expected role."


def english_note(subject: str, note: NoteSpec, i: int) -> str:
    notes = [
        f"Notice how the wording gives {subject} agency. English jokes often make objects sound like petty people.",
        "The phrase sounds calm on the surface, which lets the irritation sit underneath.",
        "The punchline depends on implication rather than direct explanation.",
        "The sentence uses everyday vocabulary but changes the scale of the situation.",
        "This is useful conversational English because the complaint is indirect and socially safe.",
        "The joke compresses a whole shared experience into one exaggerated line.",
    ]
    if "Engineering & CS" in note.folder:
        notes += [
            "Technical English often uses precise nouns; the joke comes from applying that precision to emotional chaos.",
            "Words like 'typical', 'expected', and 'temporary' can become funny when reality contradicts them.",
        ]
    if note.rating == "after-dark":
        notes += [
            "The wording is sharper than the main anthology. The joke depends on controlled rudeness, not explicit detail.",
            "This is the kind of line where tone matters: said flatly, it lands harder.",
        ]
    return notes[i % len(notes)]


def culture_note(culture: str, subject: str, i: int) -> str:
    if culture == "Meme Literacy":
        return f"This fits internet humour because {subject} is treated as a shared format: everyone recognizes the pattern before the punchline arrives."
    if culture == "Technical Project Culture":
        return f"Technical teams often joke by turning uncertainty around {subject} into calm process language."
    if culture == "Engineering Communication":
        return "The humour uses engineering-style precision to say something emotionally obvious without sounding emotional."
    if culture == "Workplace Small Talk":
        return "The line is a complaint disguised as routine office language, which is a common workplace survival skill."
    if culture == "Politeness and Insults":
        return "The surface is controlled, but the implication is critical. That gap is a common source of English humour."
    if culture == "Dating App Humour":
        return "The joke relies on the distance between self-presentation and actual behaviour."
    if culture == "Internet Generations":
        return "The rhythm resembles online humour: short setup, familiar frustration, then a compact overreaction."
    return "The joke depends on shared social expectations more than difficult vocabulary."


def write_note(note: NoteSpec) -> list[JokeRecord]:
    records: list[JokeRecord] = []
    related = note.related + [wiki("Jokes by Topic"), wiki("Jokes by Mechanism"), wiki("Jokes by Rating")]
    content = [
        frontmatter(note.title, note.rating, note.tags, related, note.warnings),
        f"# {note.title}\n\n",
        f"This note collects jokes about {note.title.lower()}. The jokes are meant to read first as an anthology; open the collapsed callouts when you want the English, culture, or humour mechanism behind them.\n\n",
        "Related: " + " · ".join(related[:6]) + "\n\n",
        "## Jokes\n\n",
    ]

    used_ids = set()
    for i in range(note.count):
        subject = note_subject(note, i)
        mechanisms = choose_mechanisms(note, i)
        culture = choose_culture(note, i)
        title = make_title(subject, note, i)
        block_id = slugify(f"{note.title}-{title}-{i + 1:03d}")
        while block_id in used_ids:
            block_id = f"{block_id}-{i}"
        used_ids.add(block_id)
        text, form, mood, _ = make_joke_text(note, subject, i)
        links = [topic_link(note)] + [wiki(m) for m in mechanisms] + [wiki(culture)]
        content.extend(
            [
                f"## {title} ^{block_id}\n\n",
                text + "\n\n",
                "Links: " + " · ".join(links) + "\n\n",
                "> [!note]- Why it works\n",
                f"> {explanation(mechanisms, subject, note)}\n\n",
                "> [!tip]- English to notice\n",
                f"> {english_note(subject, note, i)}\n\n",
            ]
        )
        if i % 3 == 0:
            content.extend(["> [!info]- Cultural context\n", f"> {culture_note(culture, subject, i)}\n\n"])
        records.append(JokeRecord(note, title, block_id, mechanisms, culture, note.rating, form, mood))

    note.path.parent.mkdir(parents=True, exist_ok=True)
    note.path.write_text("".join(content), encoding="utf-8")
    return records


def write_start_notes(records: list[JokeRecord]) -> None:
    start = ROOT / "00 Start Here"
    start.mkdir(parents=True, exist_ok=True)
    sample_links = "\n".join(f"- {record.link}" for record in spread(records, 12))
    (start / "Start Here.md").write_text(
        frontmatter("Start Here", "clean", ["jokes/start-here"], ["[[How to Read This Anthology]]", "[[Start With These 50]]"])
        + "# Start Here\n\n"
        + "This is a large Obsidian humour anthology for advanced English exposure. Read the jokes first. Open the collapsed callouts only when you want the mechanism, tone, or language note.\n\n"
        + "Core paths:\n\n"
        + "- [[How to Read This Anthology]]\n"
        + "- [[Rating System]]\n"
        + "- [[Start With These 50]]\n"
        + "- [[Engineering & CS Map]]\n"
        + "- [[Internet Culture Map]]\n"
        + "- [[After Dark Map]]\n\n"
        + "A few first stops:\n\n"
        + sample_links
        + "\n",
        encoding="utf-8",
    )
    (start / "How to Read This Anthology.md").write_text(
        frontmatter("How to Read This Anthology", "clean", ["jokes/start-here"], ["[[Start Here]]", "[[Rating System]]"])
        + "# How to Read This Anthology\n\n"
        + "Each note is designed for browsing. Jokes appear first, while explanations are tucked into collapsed callouts.\n\n"
        + "- Follow topic links when you want more of the same subject.\n"
        + "- Follow mechanism links when you want to understand how the humour works.\n"
        + "- Follow culture links when the joke depends on English-speaking social habits.\n"
        + "- Use [[After Dark Map]] only when you deliberately want the separated adult wing.\n",
        encoding="utf-8",
    )
    (start / "Rating System.md").write_text(
        frontmatter("Rating System", "clean", ["jokes/meta"], ["[[After Dark Map]]", "[[Jokes by Rating]]"])
        + "# Rating System\n\n"
        + "- `clean`: safe, witty, no strong swearing or sexual material.\n"
        + "- `adult`: cynicism, dating, mild swearing, and sharper social humour.\n"
        + "- `mixed`: note contains both clean and adult entries, but no after-dark material.\n"
        + "- `after-dark`: rude, dark, taboo, sexual-reference, political, or chaotic internet humour. These notes live under [[After Dark Map]].\n\n"
        + "The main anthology avoids `after-dark` frontmatter. Anything stronger is separated into `80 After Dark/`.\n",
        encoding="utf-8",
    )
    (start / "Source and Adaptation Notes.md").write_text(
        frontmatter("Source and Adaptation Notes", "clean", ["jokes/meta"], ["[[Start Here]]"])
        + "# Source and Adaptation Notes\n\n"
        + "This MVP is primarily original or adapted-for-study material generated for a personal Obsidian anthology. It avoids copying large blocks from existing sources. Internet and meme notes focus on durable joke grammar, caption habits, tone, and culture rather than trying to archive current live memes.\n\n"
        + "A later image pass can add a small set of personal-reference meme images or generated cover assets after the text MVP is reviewed.\n",
        encoding="utf-8",
    )


def write_hubs(records: list[JokeRecord]) -> None:
    by_mech: dict[str, list[JokeRecord]] = defaultdict(list)
    by_culture: dict[str, list[JokeRecord]] = defaultdict(list)
    for record in records:
        for mech in record.mechanisms:
            by_mech[mech].append(record)
        by_culture[record.culture].append(record)

    mech_dir = ROOT / "20 Humour Mechanics"
    mech_dir.mkdir(parents=True, exist_ok=True)
    for name, definition in MECHANISMS.items():
        examples = spread(by_mech.get(name, []), 25)
        related = [m for m in MECHANISMS if m != name][:5]
        body = (
            frontmatter(name, "clean", [f"humour/{slugify(name)}"], [wiki(r) for r in related])
            + f"# {name}\n\n"
            + definition
            + "\n\n## Best Examples\n\n"
            + "\n".join(f"- {record.link}" for record in examples)
            + "\n\n## Related\n\n"
            + "\n".join(f"- [[{r}]]" for r in related)
            + "\n"
        )
        (mech_dir / f"{name}.md").write_text(body, encoding="utf-8")

    culture_dir = ROOT / "30 Culture Notes"
    culture_dir.mkdir(parents=True, exist_ok=True)
    for name, definition in CULTURE_NOTES.items():
        examples = spread(by_culture.get(name, []), 20)
        body = (
            frontmatter(name, "clean", [f"culture/{slugify(name)}"], ["[[Jokes by Topic]]", "[[Jokes by Mechanism]]"])
            + f"# {name}\n\n"
            + definition
            + "\n\n## Useful Patterns\n\n"
            + "- Read for implication before vocabulary.\n"
            + "- Notice the social role of understatement, exaggeration, and politeness.\n"
            + "- Revisit the examples after reading the linked anthology notes.\n\n"
            + "## Examples\n\n"
            + "\n".join(f"- {record.link}" for record in examples)
            + "\n"
        )
        (culture_dir / f"{name}.md").write_text(body, encoding="utf-8")


def write_indexes(records: list[JokeRecord], specs: list[NoteSpec]) -> None:
    index_dir = ROOT / "90 Indexes"
    index_dir.mkdir(parents=True, exist_ok=True)

    by_rating = defaultdict(list)
    by_mech = defaultdict(list)
    by_topic = defaultdict(list)
    by_mood = defaultdict(list)
    by_form = defaultdict(list)
    for record in records:
        by_rating[record.rating].append(record)
        by_topic[record.note.title].append(record)
        by_mood[record.mood].append(record)
        by_form[record.form].append(record)
        for mech in record.mechanisms:
            by_mech[mech].append(record)

    def write_index(name: str, body: str, related=None):
        (index_dir / f"{name}.md").write_text(
            frontmatter(name, "clean", ["jokes/index"], related or ["[[Start Here]]"]) + f"# {name}\n\n" + body,
            encoding="utf-8",
        )

    write_index("Start With These 50", "\n".join(f"- {r.link}" for r in spread(records, 50)) + "\n")
    write_index("Best One-Liners", "\n".join(f"- {r.link}" for r in spread(by_form["one-liner"], 80)) + "\n")
    write_index("Best Dialogue Jokes", "\n".join(f"- {r.link}" for r in spread(by_form["dialogue"], 80)) + "\n")

    mood_body = []
    for mood, items in sorted(by_mood.items()):
        mood_body.append(f"## {mood.title()}\n")
        mood_body.extend(f"- {r.link}" for r in spread(items, 35))
        mood_body.append("")
    write_index("Jokes by Mood", "\n".join(mood_body))

    rating_body = []
    for rating in ["clean", "adult", "mixed", "after-dark"]:
        rating_body.append(f"## {rating}\n")
        rating_body.extend(f"- {r.link}" for r in spread(by_rating.get(rating, []), 50))
        rating_body.append("")
    write_index("Jokes by Rating", "\n".join(rating_body), ["[[Rating System]]", "[[After Dark Map]]"])

    mech_body = []
    for mech in MECHANISMS:
        mech_body.append(f"## {mech}\n")
        mech_body.extend(f"- {r.link}" for r in spread(by_mech.get(mech, []), 25))
        mech_body.append("")
    write_index("Jokes by Mechanism", "\n".join(mech_body), ["[[Misdirection]]", "[[Deadpan]]"])

    topic_body = []
    for spec in specs:
        topic_body.append(f"## {spec.title}\n")
        topic_body.append(f"- {topic_link(spec)}")
        topic_body.extend(f"- {r.link}" for r in spread(by_topic.get(spec.title, []), 8))
        topic_body.append("")
    write_index("Jokes by Topic", "\n".join(topic_body))

    engineering = [r for r in records if "Engineering & CS" in r.note.folder]
    write_index(
        "Engineering & CS Map",
        "Start here for engineering, CS, electronics, electrical, embedded, and lab humour.\n\n"
        + "\n".join(f"- {topic_link(s)}" for s in specs if "Engineering & CS" in s.folder)
        + "\n\n## Strong Examples\n\n"
        + "\n".join(f"- {r.link}" for r in spread(engineering, 60))
        + "\n",
        ["[[Technical Project Culture]]", "[[Engineering Communication]]", "[[Debugging]]"],
    )

    internet = [r for r in records if "Tech & Internet" in r.note.folder]
    write_index(
        "Internet Culture Map",
        "Internet humour is treated as one part of the anthology, focused on durable formats and tone.\n\n"
        + "\n".join(f"- {topic_link(s)}" for s in specs if "Tech & Internet" in s.folder)
        + "\n\n## Examples\n\n"
        + "\n".join(f"- {r.link}" for r in spread(internet, 60))
        + "\n",
        ["[[Meme Literacy]]", "[[Internet Generations]]"],
    )

    british = [r for r in records if "British" in r.note.title or "Regional" in r.note.folder or "Understatement" in r.mechanisms]
    american = [r for r in records if "American" in r.note.title or "Work" in r.note.folder or "Overstatement" in r.mechanisms]
    write_index("British Humour Trail", "\n".join(f"- {r.link}" for r in spread(british, 60)) + "\n", ["[[British vs American Tone]]"])
    write_index("American Humour Trail", "\n".join(f"- {r.link}" for r in spread(american, 60)) + "\n", ["[[American Optimism vs British Pessimism]]"])

    after = [r for r in records if r.rating == "after-dark"]
    write_index(
        "After Dark Map",
        "This map links the separated after-dark wing. Expect sharper adult tone, crude references, cynicism, taboo topics, and chaotic internet humour.\n\n"
        + "\n".join(f"- {topic_link(s)}" for s in specs if s.rating == "after-dark")
        + "\n\n## Examples\n\n"
        + "\n".join(f"- {r.link}" for r in spread(after, 70))
        + "\n",
        ["[[Rating System]]"],
    )


def write_after_dark_index(records: list[JokeRecord], specs: list[NoteSpec]) -> None:
    after_records = [record for record in records if record.rating == "after-dark"]
    after_specs = [spec for spec in specs if spec.rating == "after-dark"]
    path = ROOT / "80 After Dark" / "After Dark Index.md"
    body = (
        frontmatter(
            "After Dark Index",
            "after-dark",
            ["jokes/after-dark", "jokes/index"],
            ["[[After Dark Map]]", "[[Rating System]]"],
            ["adult", "dark", "crude", "taboo"],
        )
        + "# After Dark Index\n\n"
        + "This is the separated adult wing. It is intentionally outside the main anthology flow.\n\n"
        + "## Notes\n\n"
        + "\n".join(f"- {topic_link(spec)}" for spec in after_specs)
        + "\n\n## Sample Entries\n\n"
        + "\n".join(f"- {record.link}" for record in spread(after_records, 80))
        + "\n"
    )
    path.write_text(body, encoding="utf-8")


def write_progress(records: list[JokeRecord]) -> None:
    progress = ROOT / "00 Start Here" / "Build Progress.md"
    md_count = len(list(ROOT.rglob("*.md"))) + (0 if progress.exists() else 1)
    joke_count = len(records)
    progress.write_text(
        "# Build Progress\n\n"
        f"Updated: {TODAY}\n\n"
        "| Stage | Status | Joke Count | Markdown Files | Notes |\n"
        "|---|---|---:|---:|---|\n"
        f"| 0 Scaffold | completed | 0 | {md_count} | Folder structure and starter notes generated. |\n"
        f"| 1 Hubs and indexes | completed | 0 | {md_count} | Mechanism, culture, and index notes generated. |\n"
        f"| 2 Engineering & CS | completed | {sum(1 for r in records if 'Engineering & CS' in r.note.folder)} | {md_count} | Technical cluster generated and indexed. |\n"
        f"| 3 Tech, internet, work | completed | {sum(1 for r in records if 'Tech & Internet' in r.note.folder or 'Work & Office' in r.note.folder)} | {md_count} | Tech, internet, and office clusters generated. |\n"
        f"| 4 Everyday, relationships, language | completed | {sum(1 for r in records if any(x in r.note.folder for x in ['Everyday Life', 'Relationships', 'Language & Wordplay']))} | {md_count} | Everyday, relationship, and language clusters generated. |\n"
        f"| 5 Regional, forms, mood | completed | {sum(1 for r in records if any(x in r.note.folder for x in ['Regional Humour', 'Forms', 'Mood']))} | {md_count} | Regional, form, and mood clusters generated. |\n"
        f"| 6 After Dark | completed | {sum(1 for r in records if r.rating == 'after-dark')} | {md_count} | After-dark wing generated and separated. |\n"
        f"| 7 Mechanics, culture, indexes | completed | {joke_count} | {md_count} | Hubs and indexes populated. |\n"
        f"| 8 Verification | in-progress | {joke_count} | {md_count} | Run final verification commands. |\n\n"
        "Next stage: Stage 8 Verification and cleanup.\n",
        encoding="utf-8",
    )


def clean_generated_dirs() -> None:
    for name in ["00 Start Here", "10 Anthology", "20 Humour Mechanics", "30 Culture Notes", "80 After Dark", "90 Indexes", "assets"]:
        path = ROOT / name
        if path.exists():
            shutil.rmtree(path)
    for name in ["assets/covers", "assets/memes", "assets/references"]:
        (ROOT / name).mkdir(parents=True, exist_ok=True)


def main() -> None:
    clean_generated_dirs()
    specs = make_specs()
    records: list[JokeRecord] = []
    for spec in specs:
        records.extend(write_note(spec))
    write_start_notes(records)
    write_hubs(records)
    write_indexes(records, specs)
    write_after_dark_index(records, specs)
    write_progress(records)


if __name__ == "__main__":
    main()
