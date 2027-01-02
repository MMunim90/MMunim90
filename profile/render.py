
from pathlib import Path
import json
import re
import base64
from html import escape
import urllib.request
import xml.etree.ElementTree as ET
from textwrap import dedent
from datetime import date, timedelta


# ==========================================
# PATH CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
PROFILE_DIR = ROOT / "profile"
CONFIG_PATH = PROFILE_DIR / "config.json"
CARDS_DIR = PROFILE_DIR / "cards"
README_PATH = ROOT / "README.md"

CARDS_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# LOAD CONFIGURATION
# ==========================================

def load_config():
    if not CONFIG_PATH.exists():
        raise FileNotFoundError("config.json was not found!")

    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        return json.load(file)
    
    
# ==========================================
# LOAD LIVE GITHUB DATA
# ==========================================

GITHUB_DATA_PATH = PROFILE_DIR / "data" / "github.json"


def load_github_data():
    if not GITHUB_DATA_PATH.exists():
        print("Warning: github.json not found. Live GitHub cards will be skipped.")
        return {}

    with open(GITHUB_DATA_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


# ==========================================
# SVG CARD GENERATOR
# ==========================================


def create_card(title, content, height=220, show_background=True):

    background_markup = ""

    if show_background:
        background_markup = f'''
        <rect width="1100" height="{height}" rx="16"
              fill="url(#card-bg)" stroke="#253247"/>

        <rect x="0" y="0" width="5" height="{height}"
              rx="2" fill="url(#accent)"/>
        '''

    return f"""<svg xmlns="http://www.w3.org/2000/svg"
    width="1100"
    height="{height}"
    viewBox="0 0 1100 {height}"
    role="img"
    aria-label="{escape(title)}">

    <defs>
        <linearGradient id="card-bg" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#111827"/>
            <stop offset="100%" stop-color="#0B1120"/>
        </linearGradient>

        <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stop-color="#22D3EE"/>
            <stop offset="100%" stop-color="#8B5CF6"/>
        </linearGradient>
    </defs>

    {background_markup}

    <text x="38" y="48"
          font-family="Arial, sans-serif"
          font-size="23"
          font-weight="700"
          fill="#E5E7EB">
        {escape(title)}
    </text>

    {content}

    </svg>"""


def save_card(filename, svg):
    path = CARDS_DIR / filename
    path.write_text(svg, encoding="utf-8")
    print(f"Generated: {path.relative_to(ROOT)}")


# ==========================================
# ABOUT CARD
# ==========================================

def generate_about(config):
    about = config.get("about", [])

    content = ""

    for index, paragraph in enumerate(about):
        y = 90 + index * 29

        content += f"""
        <text x="40" y="{y}"
              font-family="Arial, sans-serif"
              font-size="15"
              fill="#CBD5E1">
            {escape(paragraph)}
        </text>
        """

    height = max(160, 110 + len(about) * 29)

    save_card(
        "02-about.svg",
        create_card("ABOUT ME", content, height)
    )


# ==========================================
# TECH STACK CARD
# ==========================================

def generate_stack(config):
    skills = config.get("skills", {})

    content = ""
    y = 88

    for category, technologies in skills.items():

        label = category.replace("_", " ").title()

        content += f"""
        <text x="40" y="{y}"
              font-family="Arial, sans-serif"
              font-size="15"
              font-weight="700"
              fill="#67E8F9">
            {escape(label)}
        </text>
        """

        tech_text = "  •  ".join(str(item) for item in technologies)

        content += f"""
        <text x="190" y="{y}"
              font-family="Arial, sans-serif"
              font-size="15"
              fill="#CBD5E1">
            {escape(tech_text)}
        </text>
        """

        y += 35

    save_card(
        "03-stack.svg",
        create_card("TECHNOLOGY STACK", content, max(190, y + 20))
    )


# ==========================================
# GITHUB / PROBLEM SOLVING CARD
# ==========================================

def generate_stats(config):
    cp = config.get("competitive_programming", {})

    problems = cp.get("problems_solved", "600+")
    platforms = cp.get("platforms", [])

    content = f"""
    <rect x="40" y="78" width="300" height="95"
          rx="12" fill="#172338" stroke="#334155"/>

    <text x="65" y="112"
          font-family="Arial, sans-serif"
          font-size="13" fill="#94A3B8">
        TOTAL PROBLEMS SOLVED
    </text>

    <text x="65" y="151"
          font-family="Arial, sans-serif"
          font-size="32" font-weight="800"
          fill="#67E8F9">
        {escape(str(problems))}
    </text>

    <text x="390" y="102"
          font-family="Arial, sans-serif"
          font-size="15" font-weight="700"
          fill="#C4B5FD">
        Competitive Programming Platforms
    </text>

    <text x="390" y="133"
          font-family="Arial, sans-serif"
          font-size="14" fill="#CBD5E1">
        {len(platforms)} platforms listed in your profile
    </text>
    """

    save_card(
        "04-stats.svg",
        create_card("PROBLEM SOLVING", content, 210)
    )
    
    

# ==========================================
# PREMIUM LIVE GITHUB STATISTICS CARD
# ==========================================

def generate_github_stats(github_data):

    if not github_data:
        return

    repo_stats = github_data.get("repository_statistics", {})

    stats = [
        ("PUBLIC REPOSITORIES", github_data.get("public_repositories", 0), "#22D3EE"),
        ("TOTAL STARS", repo_stats.get("total_stars", 0), "#A78BFA"),
        ("TOTAL FORKS", repo_stats.get("total_forks", 0), "#38BDF8"),
        ("FOLLOWERS", github_data.get("followers", 0), "#34D399")
    ]

    # ======================================
    # METRIC CARDS
    # ======================================

    content = ""

    for index, (label, value, accent) in enumerate(stats):

        x = 40 + index * 265

        content += f"""
        <g>
            <rect x="{x}" y="76"
                  width="235" height="112"
                  rx="14"
                  fill="#111C2E"
                  stroke="#263750"
                  stroke-width="1"/>

            <rect x="{x}" y="76"
                  width="235" height="3"
                  rx="2"
                  fill="{accent}"/>

            <text x="{x + 20}" y="111"
                  font-family="Arial, sans-serif"
                  font-size="11"
                  font-weight="700"
                  letter-spacing="1"
                  fill="#94A3B8">
                {escape(label)}
            </text>

            <text x="{x + 20}" y="158"
                  font-family="Arial, sans-serif"
                  font-size="34"
                  font-weight="800"
                  fill="#F8FAFC">
                {escape(str(value))}
            </text>

            <circle cx="{x + 207}" cy="151"
                    r="4"
                    fill="{accent}"/>
        </g>
        """

    # ======================================
    # REPOSITORY LANGUAGES
    # ======================================

    languages = repo_stats.get("languages", {})

    language_items = sorted(
        languages.items(),
        key=lambda item: item[1],
        reverse=True
    )[:6]

    total_bytes = sum(count for _, count in language_items)

    content += """
    <text x="40" y="235"
          font-family="Arial, sans-serif"
          font-size="17"
          font-weight="700"
          fill="#F1F5F9">
        Repository Languages
    </text>

    <text x="40" y="256"
          font-family="Arial, sans-serif"
          font-size="11"
          fill="#64748B">
        Most used languages across public repositories
    </text>
    """

    language_colors = [
        "#22D3EE",
        "#8B5CF6",
        "#38BDF8",
        "#34D399",
        "#FBBF24",
        "#F472B6"
    ]

    if language_items and total_bytes > 0:

        # ======================================
        # LANGUAGE DISTRIBUTION BAR
        # ======================================

        bar_x = 40
        bar_y = 278
        bar_width = 1020
        current_x = bar_x

        for index, (language, count) in enumerate(language_items):

            percentage = (count / total_bytes) * 100
            segment_width = (count / total_bytes) * bar_width
            color = language_colors[index]

            content += f"""
            <rect x="{current_x:.2f}" y="{bar_y}"
                  width="{segment_width:.2f}" height="10"
                  fill="{color}"/>
            """

            current_x += segment_width

        # ======================================
        # LANGUAGE DETAILS
        # ======================================

        for index, (language, count) in enumerate(language_items):

            column = index % 3
            row = index // 3

            x = 40 + column * 350
            y = 330 + row * 65

            percentage = (count / total_bytes) * 100
            color = language_colors[index]

            content += f"""
            <g>
                <circle cx="{x + 5}" cy="{y - 5}"
                        r="4"
                        fill="{color}"/>

                <text x="{x + 18}" y="{y}"
                      font-family="Arial, sans-serif"
                      font-size="13"
                      font-weight="700"
                      fill="#E2E8F0">
                    {escape(language)}
                </text>

                <text x="{x + 300}" y="{y}"
                      text-anchor="end"
                      font-family="Arial, sans-serif"
                      font-size="12"
                      font-weight="700"
                      fill="{color}">
                    {percentage:.1f}%
                </text>

                <rect x="{x}" y="{y + 13}"
                      width="300" height="5"
                      rx="3"
                      fill="#253247"/>

                <rect x="{x}" y="{y + 13}"
                      width="{300 * percentage / 100:.2f}"
                      height="5"
                      rx="3"
                      fill="{color}"/>
            </g>
            """

    else:

        content += """
        <text x="40" y="310"
              font-family="Arial, sans-serif"
              font-size="13"
              fill="#94A3B8">
            No programming language data available yet.
        </text>
        """

    # ======================================
    # GENERATE SVG CARD
    # ======================================

    save_card(
        "06-github-stats.svg",
        create_card(
            "GITHUB ANALYTICS",
            content,
            485
        )
    )
    

# ==========================================
# FEATURED PROJECT CONFIGURATION
# ==========================================

FEATURED_PROJECTS = [
    {
        "name": "DACP",
        "category": "DEVELOPER PLATFORM",
        "description": "A coding platform featuring programming challenges, contests, developer profiles, and rating systems.",
        "details": ["CHALLENGES", "CONTESTS", "RATINGS"],
        "url": "https://github.com/MMunim90/Developer-Assessment-and-Coding-Platform"
    },
    {
        "name": "MechaLink",
        "category": "COLLABORATIVE PROJECT",
        "description": "A collaborative web application showcasing connected services and application workflows.",
        "details": ["WEB APPLICATION", "COLLABORATION", "DEVELOPMENT"],
        "url": "https://github.com/Alireja-khan/Mecha-Link"
    },
    {
        "name": "EventHive",
        "category": "EVENT MANAGEMENT",
        "description": "An event-focused platform designed to bring event discovery and management into one place.",
        "details": ["EVENTS", "DISCOVERY", "MANAGEMENT"],
        "url": "https://github.com/MMunim90/EventHive"
    },
    {
        "name": "BrickBase",
        "category": "REAL ESTATE PLATFORM",
        "description": "A real estate marketplace for discovering properties, managing listings, and connecting buyers with agents.",
        "details": ["PROPERTIES", "LISTINGS", "DASHBOARD"],
        "url": "https://github.com/MMunim90/real-estate-platform-client"
    },
    {
        "name": "LibraryHub",
        "category": "LIBRARY MANAGEMENT",
        "description": "A library management application designed to organize books, members, borrowing, and library operations.",
        "details": ["BOOKS", "MEMBERS", "MANAGEMENT"],
        "url": "https://github.com/MMunim90/LibraryHub---Library-Management-System"
    },
    {
        "name": "Student Life",
        "category": "STUDENT PRODUCTIVITY",
        "description": "A student-focused application bringing everyday academic and productivity tools together.",
        "details": ["STUDENT TOOLS", "PRODUCTIVITY", "ACADEMIC"],
        "url": "https://github.com/MMunim90/student-life-client"
    }
]

    

# ==========================================
# PREMIUM INDIVIDUAL PROJECT CARDS
# ==========================================

def generate_projects(github_data=None):
    """Generate six individual featured project SVG cards."""

    output_dir = CARDS_DIR / "projects"
    output_dir.mkdir(parents=True, exist_ok=True)

    for index, project in enumerate(FEATURED_PROJECTS, start=1):

        name = project["name"]
        category = project["category"]
        description = project["description"]
        details = project["details"]

        width = 380
        height = 190

        # Technology / feature tags
        tag_markup = ""
        tag_x = 22

        for tag in details:

            tag_width = max(65, len(tag) * 6 + 18)

            tag_markup += f"""
                <rect
                    x="{tag_x}"
                    y="125"
                    width="{tag_width}"
                    height="23"
                    rx="6"
                    fill="#1B2638"
                    stroke="#334155"
                    stroke-width="0.7"
                />

                <text
                    x="{tag_x + tag_width / 2}"
                    y="140"
                    text-anchor="middle"
                    font-family="Arial, sans-serif"
                    font-size="8"
                    font-weight="600"
                    letter-spacing="0.3"
                    fill="#CBD5E1">
                    {escape(tag)}
                </text>
            """

            tag_x += tag_width + 7

        # Project description wrapping
        description_lines = []

        words = description.split()
        current_line = ""

        for word in words:

            test_line = (
                f"{current_line} {word}".strip()
            )

            if len(test_line) > 48:
                description_lines.append(current_line)
                current_line = word
            else:
                current_line = test_line

        if current_line:
            description_lines.append(current_line)

        description_markup = ""

        for line_index, line in enumerate(description_lines[:2]):

            description_markup += f"""
                <text
                    x="22"
                    y="{88 + line_index * 17}"
                    font-family="Arial, sans-serif"
                    font-size="11"
                    fill="#94A3B8">
                    {escape(line)}
                </text>
            """

        # Individual SVG card
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg"
            width="{width}"
            height="{height}"
            viewBox="0 0 {width} {height}">

            <defs>
                <linearGradient id="card-bg"
                    x1="0" y1="0" x2="1" y2="1">

                    <stop offset="0%"
                        stop-color="#151B2B"/>

                    <stop offset="100%"
                        stop-color="#0B1120"/>
                </linearGradient>

                <linearGradient id="accent"
                    x1="0" y1="0" x2="1" y2="0">

                    <stop offset="0%"
                        stop-color="#38BDF8"/>

                    <stop offset="100%"
                        stop-color="#8B5CF6"/>
                </linearGradient>
            </defs>

            <!-- Main card -->
            <rect
                x="1"
                y="1"
                width="378"
                height="188"
                rx="14"
                fill="url(#card-bg)"
                stroke="#263247"
                stroke-width="1.2"
            />

            <!-- Top accent -->
            <rect
                x="18"
                y="1"
                width="85"
                height="3"
                rx="2"
                fill="url(#accent)"
            />

            <!-- Project number -->
            <text
                x="22"
                y="29"
                font-family="Arial, sans-serif"
                font-size="11"
                font-weight="700"
                letter-spacing="1"
                fill="#64748B">
                PROJECT / {index:02d}
            </text>

            <!-- Category -->
            <text
                x="358"
                y="29"
                text-anchor="end"
                font-family="Arial, sans-serif"
                font-size="8"
                font-weight="700"
                letter-spacing="0.5"
                fill="#8B5CF6">
                {escape(category)}
            </text>

            <!-- Project title -->
            <text
                x="22"
                y="66"
                font-family="Arial, sans-serif"
                font-size="21"
                font-weight="700"
                fill="#F1F5F9">
                {escape(name)}
            </text>

            <!-- Description -->
            {description_markup}

            <!-- Feature tags -->
            {tag_markup}

            <!-- Divider -->
            <line
                x1="22"
                y1="160"
                x2="358"
                y2="160"
                stroke="#263247"
                stroke-width="1"
            />

            <!-- Repository indicator -->
            <circle
                cx="28"
                cy="175"
                r="4"
                fill="#38BDF8"
            />

            <text
                x="39"
                y="179"
                font-family="Arial, sans-serif"
                font-size="10"
                font-weight="600"
                fill="#94A3B8">
                GITHUB REPOSITORY
            </text>

            <!-- Arrow -->
            <text
                x="356"
                y="180"
                text-anchor="end"
                font-family="Arial, sans-serif"
                font-size="15"
                font-weight="700"
                fill="#38BDF8">
                &#8599;
            </text>

        </svg>'''

        filename = f"{safe_slug(name)}.svg"

        (output_dir / filename).write_text(
            svg,
            encoding="utf-8"
        )

    print("Six featured project cards generated.")


# ==========================================
# COMPETITIVE PROGRAMMING PLATFORMS
# ==========================================

def download_competitive_icon(platform_name, icons_dir):
    """Download a Simple Icons SVG for a supported platform."""
    slug_map = {
        "codeforces": "codeforces",
        "leetcode": "leetcode",
        "codechef": "codechef",
        "atcoder": "atcoder",
        "hackerrank": "hackerrank",
        "geeksforgeeks": "geeksforgeeks",
        "geeks for geeks": "geeksforgeeks",
        "codewars": "codewars",
        "topcoder": "topcoder",
        "spoj": "spoj",
        "beecrowd": "beecrowd",
        "lightoj": "lightoj",
        "cses": "cses",
    }
    normalized = platform_name.strip().lower()
    slug = slug_map.get(normalized, re.sub(r"[^a-z0-9]+", "", normalized))
    icon_path = icons_dir / f"{slug}.svg"

    if icon_path.exists():
        return icon_path

    url = f"https://cdn.simpleicons.org/{slug}/FFFFFF"
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=12) as response:
            data = response.read()
        root = ET.fromstring(data)
        if root.tag.split("}")[-1] != "svg":
            raise ValueError("Downloaded content is not SVG.")
        icon_path.write_bytes(data)
        print(f"Downloaded competitive icon: {icon_path.name}")
        return icon_path
    except Exception as error:
        print(f"Could not download icon for {platform_name}: {error}")
        return None



def safe_slug(value):
    """Convert a name into a safe filename."""
    return re.sub(
        r"[^a-z0-9]+",
        "-",
        str(value).lower()
    ).strip("-")



def create_profile_tile(
    name,
    subtitle,
    icon_markup="",
    accent="#38BDF8",
    width=300,
    height=88
):
    name = escape(str(name))
    subtitle = escape(str(subtitle))

    return f'''<svg xmlns="http://www.w3.org/2000/svg"
        width="{width}"
        height="{height}"
        viewBox="0 0 {width} {height}">

        <defs>
            <linearGradient id="card-bg" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stop-color="#151B2B"/>
                <stop offset="100%" stop-color="#0B1120"/>
            </linearGradient>

            <linearGradient id="accent-bg" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stop-color="{accent}" stop-opacity="0.95"/>
                <stop offset="100%" stop-color="{accent}" stop-opacity="0.35"/>
            </linearGradient>
        </defs>

        <!-- Card background -->
        <rect
            x="1"
            y="1"
            width="{width - 2}"
            height="{height - 2}"
            rx="15"
            fill="url(#card-bg)"
            stroke="#263247"
            stroke-width="1.2"
        />

        <!-- Accent line -->
        <rect
            x="1"
            y="15"
            width="3"
            height="{height - 30}"
            rx="2"
            fill="url(#accent-bg)"
        />

        <!-- Icon container -->
        <rect
            x="17"
            y="19"
            width="50"
            height="50"
            rx="12"
            fill="#1D293B"
            stroke="#334155"
            stroke-width="1"
        />

        <!-- Platform icon -->
        {icon_markup}

        <!-- Platform name -->
        <text
            x="82"
            y="39"
            fill="#F1F5F9"
            font-family="Segoe UI, Arial, sans-serif"
            font-size="15"
            font-weight="700">
            {name}
        </text>

        <!-- Username / subtitle -->
        <text
            x="82"
            y="59"
            fill="#94A3B8"
            font-family="Segoe UI, Arial, sans-serif"
            font-size="11">
            {subtitle}
        </text>

        <!-- Arrow indicator -->
        <circle
            cx="{width - 25}"
            cy="{height // 2}"
            r="11"
            fill="#1E293B"
        />

        <path
            d="M {width - 29} {height // 2}
               L {width - 21} {height // 2}
               M {width - 25} {height // 2 - 4}
               L {width - 21} {height // 2}
               L {width - 25} {height // 2 + 4}"
            fill="none"
            stroke="{accent}"
            stroke-width="1.6"
            stroke-linecap="round"
            stroke-linejoin="round"
        />

    </svg>'''




def get_icon_markup(
    icon_path,
    x=27,
    y=29,
    size=30
):
    if not icon_path:
        return ""

    icon_path = Path(icon_path)

    if not icon_path.exists():
        return ""

    if icon_path.suffix.lower() == ".webp":

        with open(icon_path, "rb") as file:
            encoded = base64.b64encode(
                file.read()
            ).decode("utf-8")

        return f'''
        <image
            x="{x}"
            y="{y}"
            width="{size}"
            height="{size}"
            href="data:image/webp;base64,{encoded}"
            preserveAspectRatio="xMidYMid meet"
        />
        '''

    return ""



def generate_contributions(config):
    """Generate individual competitive programming profile cards."""

    platforms = config.get(
        "competitive_programming", {}
    ).get("platforms", [])

    icons_dir = PROFILE_DIR / "assets" / "icons" / "competitive"
    output_dir = CARDS_DIR / "competitive"

    icons_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    for platform in platforms:

        name = str(platform.get("name", "Platform"))
        username = str(platform.get("username", ""))

        # Load custom WebP icon
        icon_filename = f"{safe_slug(name)}.webp"
        icon_path = icons_dir / icon_filename

        icon_markup = get_icon_markup(
            icon_path,
            x=27,
            y=29,
            size=30
        )

        # Initials fallback if custom icon is missing
        if not icon_markup:
            initials = "".join(
                word[0] for word in name.split()[:2]
            ).upper() or "CP"

            icon_markup = (
                f'<text x="40" y="51" '
                f'text-anchor="middle" '
                f'font-family="Arial, sans-serif" '
                f'font-size="13" font-weight="700" '
                f'fill="#67E8F9">{escape(initials)}</text>'
            )

        svg = create_profile_tile(
            name=name,
            subtitle=username,
            icon_markup=icon_markup,
            accent="#38BDF8",
            width=320,
            height=88
        )

        filename = f"{safe_slug(name)}.svg"

        (output_dir / filename).write_text(
            svg,
            encoding="utf-8"
        )

    print("Competitive programming cards generated.")
    
    




# ==========================================
# PREMIUM GITHUB CONTRIBUTION SUMMARY CARD
# ==========================================

def generate_contribution_summary_card():

    output_dir = CARDS_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "github-contribution-summary.svg"

    # ==========================================
    # FETCH LIVE GITHUB CONTRIBUTIONS
    # ==========================================

    username = "MMunim90"

    api_url = (
        f"https://github-contributions-api.jogruber.de/v4/"
        f"{username}?y=all"
    )

    try:

        request = urllib.request.Request(
            api_url,
            headers={
                "User-Agent": "GitHub-Profile-Generator"
            }
        )

        with urllib.request.urlopen(request, timeout=20) as response:
            github_data = json.loads(
                response.read().decode("utf-8")
            )

        contributions = github_data.get("contributions", [])

        if not contributions:
            raise ValueError("No contribution data received.")

        # ==========================================
        # PROCESS DAILY CONTRIBUTIONS
        # ==========================================

        daily_data = [
            {
                "date": date.fromisoformat(item["date"]),
                "count": int(item["count"])
            }
            for item in contributions
        ]

        today = date.today()

        # Ignore future dates.
        daily_data = [
            item for item in daily_data
            if item["date"] <= today
        ]

        daily_data.sort(
            key=lambda item: item["date"]
        )

        if not daily_data:
            raise ValueError("No valid daily contribution records.")

        # Create date-to-count lookup.
        contribution_map = {
            item["date"]: item["count"]
            for item in daily_data
        }

        # ==========================================
        # ALL-TIME CONTRIBUTIONS
        # ==========================================

        all_time_total = sum(
            item["count"]
            for item in daily_data
        )

        # ==========================================
        # LAST 365 DAYS
        # ==========================================

        one_year_ago = today - timedelta(days=364)

        last_year_total = sum(
            item["count"]
            for item in daily_data
            if one_year_ago <= item["date"] <= today
        )

        # ==========================================
        # BUSIEST DAY
        # ==========================================

        busiest_day = max(
            daily_data,
            key=lambda item: item["count"]
        )

        # ==========================================
        # LONGEST CONTRIBUTION STREAK
        # ==========================================

        longest_streak = 0
        streak_count = 0
        previous_date = None

        for item in daily_data:

            if item["count"] > 0:

                if (
                    previous_date is not None
                    and item["date"] == previous_date + timedelta(days=1)
                ):
                    streak_count += 1

                else:
                    streak_count = 1

                longest_streak = max(
                    longest_streak,
                    streak_count
                )

                previous_date = item["date"]

            else:
                streak_count = 0
                previous_date = None

        # ==========================================
        # CURRENT CONTRIBUTION STREAK
        # ==========================================

        streak_end = today

        # If there is no contribution today,
        # check whether yesterday's streak continues.

        if contribution_map.get(today, 0) == 0:
            streak_end = today - timedelta(days=1)

        current_streak = 0
        check_date = streak_end

        while contribution_map.get(check_date, 0) > 0:

            current_streak += 1
            check_date -= timedelta(days=1)

        # ==========================================
        # DYNAMIC METRIC DATA
        # ==========================================

        top_metrics = [

            (
                "ALL-TIME CONTRIBUTIONS",
                f"{all_time_total:,}",
                "Total contributions",
                "#22D3EE"
            ),

            (
                "1 YEAR TOTAL",
                f"{last_year_total:,}",
                "Last 365 days",
                "#8B5CF6"
            ),

            (
                "BUSIEST DAY",
                f"{busiest_day['count']:,}",
                busiest_day["date"].strftime("%b %d, %Y"),
                "#38BDF8"
            ),

        ]

        bottom_metrics = [

            (
                "LONGEST STREAK",
                f"{longest_streak} Days",
                "Personal best",
                "#A78BFA"
            ),

            (
                "CURRENT STREAK",
                f"{current_streak} Days",
                "Consecutive days",
                "#34D399"
            ),

        ]

    except Exception as error:

        print(
            f"GitHub contribution fetch failed: {error}"
        )

        print(
            "Contribution summary card was not updated."
        )

        return

    # ==========================================
    # SVG DEFINITIONS
    # ==========================================

    svg = [

        '<svg xmlns="http://www.w3.org/2000/svg"',
        '     width="495" height="230" viewBox="0 0 495 230"',
        '     role="img" aria-label="GitHub contribution summary">',

        '<defs>',

        '  <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">',
        '    <stop offset="0%" stop-color="#22D3EE"/>',
        '    <stop offset="100%" stop-color="#8B5CF6"/>',
        '  </linearGradient>',

        '  <linearGradient id="bottomAccent" x1="0" y1="0" x2="1" y2="0">',
        '    <stop offset="0%" stop-color="#22D3EE" stop-opacity="0.8"/>',
        '    <stop offset="100%" stop-color="#8B5CF6" stop-opacity="0.8"/>',
        '  </linearGradient>',

        '</defs>',

        # ======================================
        # MAIN BACKGROUND
        # ======================================

        '<path d="M1 1 H484 Q494 1 494 11 V219 Q494 229 484 229 H1 Z"',
'      fill="#0B1120" stroke="#253247" stroke-width="1"/>',

        # Left vertical accent bar

        '<rect x="1" y="1" width="4" height="228"',
'      fill="url(#accent)"/>',

        # Top accent

        '<rect x="18" y="15" width="3" height="25"',
        '      fill="url(#accent)"/>',

        # ======================================
        # HEADER
        # ======================================

        '<text x="31" y="27" fill="#F1F5F9"',
        '      font-family="Arial, sans-serif"',
        '      font-size="13" font-weight="700"',
        '      letter-spacing="0.8">',
        '  CONTRIBUTION SNAPSHOT',
        '</text>',

        '<text x="31" y="43" fill="#64748B"',
        '      font-family="Arial, sans-serif"',
        '      font-size="9">',
        '  Your GitHub contribution milestones',
        '</text>',

        # Header badge

        '<rect x="378" y="17" width="99" height="21"',
        '      fill="#172338" stroke="#334155"/>',

        '<circle cx="390" cy="27.5" r="3" fill="#34D399"/>',

        '<text x="400" y="31" fill="#94A3B8"',
        '      font-family="Arial, sans-serif"',
        '      font-size="8" font-weight="700"',
        '      letter-spacing="0.5">',
        '  PROFILE STATS',
        '</text>',

        # Header separator

        '<line x1="18" y1="56" x2="477" y2="56"',
        '      stroke="#253247"/>',

    ]

    # ==========================================
    # TOP METRIC PANELS
    # ==========================================

    top_panel_positions = [18, 195, 340]
    top_panel_widths = [165, 135, 137]

    for index, (label, value, detail, color) in enumerate(top_metrics):

        x = top_panel_positions[index]
        panel_width = top_panel_widths[index]

        svg.extend([

            # Panel

            f'<rect x="{x}" y="69" width="{panel_width}" height="68"',
            '      fill="#111C2E" stroke="#263750"/>',

            # Accent indicator

            f'<rect x="{x + 12}" y="81" width="3" height="12"',
            f'      fill="{color}"/>',

            # Label

            f'<text x="{x + 22}" y="90" fill="#94A3B8"',
            '      font-family="Arial, sans-serif"',
            '      font-size="8" font-weight="700"',
            '      letter-spacing="0.3">',
            f'  {escape(label)}',
            '</text>',

            # Value

            f'<text x="{x + 12}" y="119" fill="#F8FAFC"',
            '      font-family="Arial, sans-serif"',
            '      font-size="23" font-weight="800">',
            f'  {escape(value)}',
            '</text>',

            # Detail

            f'<text x="{x + 88}" y="119" fill="#64748B"',
            '      font-family="Arial, sans-serif"',
            '      font-size="8">',
            f'  {escape(detail)}',
            '</text>',

        ])

    # ==========================================
    # BOTTOM METRIC PANELS
    # ==========================================

    for index, (label, value, detail, color) in enumerate(bottom_metrics):

        x = 18 + index * 239

        svg.extend([

            # Panel

            f'<rect x="{x}" y="150" width="231" height="62"',
            '      fill="#111C2E" stroke="#263750"/>',

            # Accent indicator

            f'<rect x="{x + 13}" y="162" width="3" height="12"',
            f'      fill="{color}"/>',

            # Label

            f'<text x="{x + 23}" y="171" fill="#94A3B8"',
            '      font-family="Arial, sans-serif"',
            '      font-size="8" font-weight="700"',
            '      letter-spacing="0.4">',
            f'  {escape(label)}',
            '</text>',

            # Value

            f'<text x="{x + 13}" y="197" fill="{color}"',
            '      font-family="Arial, sans-serif"',
            '      font-size="20" font-weight="800">',
            f'  {escape(value)}',
            '</text>',

            # Detail

            f'<text x="{x + 120}" y="196" fill="#64748B"',
            '      font-family="Arial, sans-serif"',
            '      font-size="9">',
            f'  {escape(detail)}',
            '</text>',

        ])

    # ==========================================
    # BOTTOM ACCENT
    # ==========================================

    svg.extend([

        '<rect x="18" y="222" width="459" height="2"',
        '      fill="#253247"/>',

        '<rect x="18" y="222" width="155" height="2"',
        '      fill="url(#bottomAccent)"/>',

        '</svg>',

    ])

    # ==========================================
    # SAVE SVG
    # ==========================================

    output_path.write_text(
        "\n".join(svg),
        encoding="utf-8"
    )

    print(
        "Generated: github-contribution-summary.svg"
    )

    print(
        f"All-time contributions: {all_time_total:,}"
    )

    print(
        f"Last 365 days: {last_year_total:,}"
    )

    print(
        f"Longest streak: {longest_streak} days"
    )

    print(
        f"Current streak: {current_streak} days"
    )



# ==========================================
# LEARNING / INTERESTS CARD
# ==========================================

def generate_journey(config):
    learning = config.get("learning", [])
    interests = config.get("interests", [])

    items = learning + [
        item for item in interests if item not in learning
    ]

    content = ""

    for index, item in enumerate(items):
        column = index % 2
        row = index // 2

        x = 45 + column * 510
        y = 95 + row * 42

        content += f"""
        <circle cx="{x}" cy="{y - 5}" r="4"
                fill="#22D3EE"/>

        <text x="{x + 17}" y="{y}"
              font-family="Arial, sans-serif"
              font-size="15"
              fill="#CBD5E1">
            {escape(item)}
        </text>
        """

    rows = (len(items) + 1) // 2
    height = max(150, 100 + rows * 42)

    save_card(
        "07-journey.svg",
        create_card("LEARNING & INTERESTS", content, height)
    )


# ==========================================
# CLICKABLE SOCIAL BUTTON ASSETS
# ==========================================

def _svg_icon_markup(icon_path, x, y, color="#E5E7EB", size=30):
    """Extract SVG paths and return a positioned SVG icon."""
    try:
        root = ET.parse(icon_path).getroot()
        view_box = root.attrib.get("viewBox", "0 0 24 24")
        paths = []
        for element in root.iter():
            if element.tag.split("}")[-1] == "path" and element.attrib.get("d"):
                paths.append(
                    f'<path d="{escape(element.attrib["d"], quote=True)}" fill="{color}"/>'
                )
        if not paths:
            return ""
        return (
            f'<svg x="{x}" y="{y}" width="{size}" height="{size}" '
            f'viewBox="{escape(view_box, quote=True)}">'
            f'{"".join(paths)}</svg>'
        )
    except (ET.ParseError, OSError):
        return ""



def generate_connect(config):
    """Generate individual social connection cards."""

    social_links = config.get("social_links", {})

    icons_dir = PROFILE_DIR / "assets" / "icons" / "social"
    output_dir = CARDS_DIR / "social"

    icons_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    social_labels = {
        "github": "GitHub",
        "linkedin": "LinkedIn",
        "portfolio": "Portfolio",
        "youtube": "YouTube",
        "x": "X",
        "discord": "Discord",
        "sololearn": "SoloLearn",
        "stackoverflow": "Stack Overflow",
        "kaggle": "Kaggle",
        "slideshare": "SlideShare"
    }

    social_colors = {
        "github": "#FFFFFF",
        "linkedin": "#0A66C2",
        "portfolio": "#22D3EE",
        "youtube": "#FF0000",
        "x": "#FFFFFF",
        "discord": "#5865F2",
        "sololearn": "#FFFFFF",
        "stackoverflow": "#F48024",
        "kaggle": "#20BEFF",
        "slideshare": "#008ED2"
    }

    for platform, url in social_links.items():

        if not url:
            continue

        label = social_labels.get(
            platform,
            platform.replace("_", " ").title()
        )

        # Load custom WebP icon
        icon_filename = f"{safe_slug(label)}.webp"
        icon_path = icons_dir / icon_filename

        icon_markup = get_icon_markup(
            icon_path,
            x=27,
            y=29,
            size=30
        )

        # Initials fallback if custom icon is missing
        if not icon_markup:
            initials = label[:2].upper()

            icon_markup = (
                f'<text x="40" y="51" '
                f'text-anchor="middle" '
                f'font-family="Arial, sans-serif" '
                f'font-size="13" font-weight="700" '
                f'fill="#67E8F9">{escape(initials)}</text>'
            )

        svg = create_profile_tile(
            name=label,
            subtitle="Connect with me",
            icon_markup=icon_markup,
            accent=social_colors.get(platform, "#38BDF8"),
            width=250,
            height=88
        )

        filename = f"{safe_slug(label)}.svg"

        (output_dir / filename).write_text(
            svg,
            encoding="utf-8"
        )

    print("Social connection cards generated.")



def generate_linked_cards(
    items,
    folder,
    columns=3,
    width=300
):
    cards = []

    for item in items:

        name = str(item.get("name", "Profile"))
        url = str(item.get("url", "")).strip()

        if not url or url == "#":
            continue

        filename = f"{safe_slug(name)}.svg"

        image_path = f"./profile/cards/{folder}/{filename}"

        card = (
            f'<a href="{escape(url, quote=True)}" '
            f'target="_blank" '
            f'rel="noopener noreferrer">'
            f'<img src="{image_path}" '
            f'width="{width}" '
            f'alt="{escape(name, quote=True)}" />'
            f'</a>'
        )

        cards.append(card)

    if not cards:
        return ""

    return (
        '<p align="center">\n'
        + '\n'.join(cards)
        + '\n</p>\n'
    )



# ==========================================
# PREMIUM NAVIGATION BUTTON
# ==========================================

def generate_navigation_button(label, anchor, accent="#22D3EE"):

    width = len(label) * 7 + 42
    height = 42

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg"
    width="{width}"
    height="{height}"
    viewBox="0 0 {width} {height}">

    <defs>
        <linearGradient id="border-gradient"
                        x1="0%" y1="0%"
                        x2="100%" y2="100%">
            <stop offset="0%" stop-color="{accent}"/>
            <stop offset="100%" stop-color="#8B5CF6"/>
        </linearGradient>
    </defs>

    <!-- Button Background -->
    <rect x="1" y="1"
          width="{width-2}"
          height="{height-2}"
          rx="10"
          fill="#111827"
          stroke="url(#border-gradient)"
          stroke-width="1.5"/>

    <!-- Accent Indicator -->
    <rect x="10" y="11"
          width="4"
          height="20"
          rx="2"
          fill="{accent}"/>

    <!-- Button Text -->
    <text x="{width/2 + 5}"
          y="26"
          text-anchor="middle"
          font-family="Arial, sans-serif"
          font-size="12"
          font-weight="600"
          letter-spacing="0.3"
          fill="#F1F5F9">
        {escape(label)}
    </text>

    </svg>"""

    output_dir = CARDS_DIR / "navigation"
    output_dir.mkdir(parents=True, exist_ok=True)

    filename = f"{safe_slug(anchor)}.svg"

    (output_dir / filename).write_text(
        svg,
        encoding="utf-8"
    )

    return filename


# ==========================================
# PREMIUM README GENERATOR
# ==========================================

def generate_readme(config):

    username = config.get("username", "MMunim90")
    display_name = config.get("display_name", username)
    social_links = config.get("social_links", {})

    github_data = load_github_data()

    sections = [
        ("about-me", "About Me", "02-about.svg"),
        ("technology-stack", "Tech Stack", "03-stack.svg"),
        ("problem-solving", "Problem Solving", "04-stats.svg"),
        ("competitive-programming", "Competitive Programming", "05-contributions.svg"),
        ("github-statistics", "GitHub Statistics", "06-github-stats.svg"),
        ("featured-projects", "Featured Projects", "06-projects.svg"),
        ("learning-interests", "Learning & Interests", "07-journey.svg"),
        ("connect-with-me", "Connect With Me", "08-connect.svg"),
    ]

    divider_path = PROFILE_DIR / "assets" / "divider.svg"
    footer_path = PROFILE_DIR / "assets" / "footer.svg"

    portfolio = social_links.get("portfolio")

    # ======================================
    # HEADER
    # ======================================

    readme = f"""
<div align="center">

<img src="./profile/assets/header.svg"
     width="100%"
     alt="{escape(display_name)} - Developer Profile"/>

</div>

---
"""


    # ======================================
    # PREMIUM NAVIGATION
    # ======================================

    navigation_items = [
        ("Tech Stack", "technology-stack", "#22D3EE"),
        ("Competitive Programming", "competitive-programming", "#3B82F6"),
        ("GitHub Statistics", "github-statistics", "#8B5CF6"),
        ("Featured Projects", "featured-projects", "#A78BFA"),
        ("Connect With Me", "connect-with-me", "#14B8A6")
    ]

    readme += dedent("""\
        ## Navigation

        <div align="center">

    """)

    for label, anchor, accent in navigation_items:

        filename = generate_navigation_button(
            label,
            anchor,
            accent
        )

        readme += (
            f'<a href="#{anchor}">'
            f'<img src="./profile/cards/navigation/{filename}" '
            f'alt="{escape(label, quote=True)}" '
            f'width="auto" '
            f'style="vertical-align:middle;" />'
            f'</a>'
            '&nbsp;&nbsp;&nbsp;&nbsp;'
        )

    readme += dedent("""\

        </div>

        ---

    """)
    

    # ======================================
    # PROFILE SECTIONS
    # ======================================

    for index, (anchor, label, filename) in enumerate(sections):

        # ======================================
        # COMPETITIVE PROGRAMMING
        # ======================================

        if anchor == "competitive-programming":

            cp_items = config.get(
                "competitive_programming", {}
            ).get("platforms", [])

            # Section heading
            readme += f'<a id="{anchor}"></a>\n\n'
            readme += f"## {label}\n\n"

            # Competitive programming cards
            readme += generate_linked_cards(
                cp_items,
                folder="competitive",
                columns=3,
                width=250
            )

            readme += "\n"

            # ======================================
            # SUBSECTION DIVIDER
            # ======================================

            if divider_path.exists():

                readme += dedent("""\
<div align="center">

<img src="./profile/assets/divider.svg"
     width="100%"
     alt="Section divider"/>

</div>

""")

            # ======================================
            # GITHUB CONTRIBUTION ACTIVITY
            # ======================================

            readme += dedent(f"""\
## 📊 GitHub Contribution Activity

<div align="center">

<img
    src="https://github-readme-activity-graph.vercel.app/graph?username={username}&bg_color=0B1120&color=38BDF8&line=8B5CF6&point=22D3EE&area=true&hide_border=true"
    width="100%"
    alt="GitHub Contribution Activity Graph"
/>

</div>

""")
            
            
        # ======================================
        # GITHUB STATISTICS
        # ======================================

        elif anchor == "github-statistics":

            readme += f'<a id="{anchor}"></a>\n\n'
            readme += f"## {label}\n\n"

            # ======================================
            # EXISTING GITHUB STATISTICS CARD
            # ======================================

            card_path = CARDS_DIR / filename

            if card_path.exists():

                readme += (
                    '<div align="center">\n'
                    f'<img src="./profile/cards/{filename}" '
                    'width="100%" '
                    'alt="GitHub Statistics"/>\n'
                    '</div>\n\n'
                )

            # Add vertical gap between cards
            readme += '<div style="height: 20px;"></div>\n\n'

            # ======================================
            # GENERATE CONTRIBUTION SUMMARY CARD
            # ======================================

            generate_contribution_summary_card()

            # ======================================
            # CONTRIBUTION SUMMARY CARD
            # ======================================

            readme += (
                '<div align="center">\n'
                '<img src="./profile/cards/github-contribution-summary.svg" '
                'width="100%" '
                'alt="GitHub Contribution Summary"/>\n'
                '</div>\n\n'
            )


        # ======================================
        # CONNECT WITH ME
        # ======================================

        elif anchor == "connect-with-me":

            social_name_map = {
                "github": "GitHub",
                "linkedin": "LinkedIn",
                "portfolio": "Portfolio",
                "youtube": "YouTube",
                "x": "X",
                "discord": "Discord",
                "sololearn": "SoloLearn",
                "stackoverflow": "Stack Overflow",
                "kaggle": "Kaggle",
                "slideshare": "SlideShare"
            }

            social_items = [
                {
                    "name": social_name_map.get(
                        platform,
                        platform.replace("_", " ").title()
                    ),
                    "url": url
                }
                for platform, url in social_links.items()
                if url
            ]

            readme += f'<a id="{anchor}"></a>\n\n'
            readme += f"## {label}\n\n"

            readme += generate_linked_cards(
                social_items,
                folder="social",
                columns=4,
                width=200
            )

            readme += "\n"

        # ======================================
        # FEATURED PROJECTS
        # ======================================

        elif anchor == "featured-projects":

            project_items = [
                {
                    "name": project["name"],
                    "url": project["url"]
                }
                for project in FEATURED_PROJECTS
            ]

            readme += f'<a id="{anchor}"></a>\n\n'
            readme += f"## {label}\n\n"

            readme += generate_linked_cards(
                project_items,
                folder="projects",
                columns=2,
                width=380
            )

            readme += "\n"

        # ======================================
        # OTHER PROFILE SECTIONS
        # ======================================

        else:

            card_path = CARDS_DIR / filename

            if not card_path.exists():
                continue

            readme += (
                f'<a id="{anchor}"></a>\n\n'
                f'## {label}\n\n'
                '<div align="center">\n\n'
                f'<img src="./profile/cards/{filename}"\n'
                '     width="100%"\n'
                f'     alt="{escape(label)}"/>\n\n'
                '</div>\n\n'
            )

        # ======================================
        # SECTION DIVIDER
        # ======================================

        if index < len(sections) - 1 and divider_path.exists():

            readme += dedent("""\
                <div align="center">

                <img src="./profile/assets/divider.svg"
                     width="100%"
                     alt="Section divider"/>

                </div>

            """)

    # ======================================
    # PREMIUM FOOTER
    # ======================================

    readme += "\n\n---\n\n"

    if footer_path.exists():

        readme += (
            '<div align="center">\n\n'
            '<img src="./profile/assets/footer.svg" '
            'width="100%" '
            'alt="MD. Shahan Al Munim - Developer Profile Footer"/>\n\n'
            '</div>\n'
        )

    # ======================================
    # SAVE README
    # ======================================

    README_PATH.write_text(readme, encoding="utf-8")

    print("Generated: README.md")


# ==========================================
# MAIN FUNCTION
# ==========================================

def main():

    print("\nStarting GitHub Profile Generator...\n")

    config = load_config()
    github_data = load_github_data()

    generate_about(config)
    generate_stack(config)
    generate_stats(config)
    generate_contributions(config)
    generate_github_stats(github_data)
    generate_projects(github_data)
    generate_journey(config)
    generate_connect(config)

    generate_readme(config)

    print("\nProfile generation completed successfully!")
    print("Check your README.md and profile/cards/ folder.")


if __name__ == "__main__":
    main()