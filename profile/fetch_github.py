
import json
import urllib.request
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone


# =====================================
# CONFIGURATION
# =====================================

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "profile" / "config.json"
OUTPUT_PATH = ROOT / "profile" / "data" / "github.json"

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)


# =====================================
# API REQUEST
# =====================================

def github_request(url):

    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "MMunim-GitHub-Profile"
        }
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


# =====================================
# FETCH REPOSITORIES
# =====================================

def fetch_repositories(username):

    repositories = []
    page = 1

    while True:

        url = (
            f"https://api.github.com/users/{username}/repos"
            f"?per_page=100&sort=updated&page={page}"
        )

        data = github_request(url)

        if not data:
            break

        repositories.extend(data)

        if len(data) < 100:
            break

        page += 1

    return repositories


# =====================================
# PROCESS REPOSITORIES
# =====================================

def process_repositories(repositories):

    total_stars = sum(
        repo["stargazers_count"] for repo in repositories
    )

    total_forks = sum(
        repo["forks_count"] for repo in repositories
    )

    languages = Counter()

    for repo in repositories:

        language = repo.get("language")

        if language:
            languages[language] += 1

    recent_repositories = []

    for repo in repositories[:6]:

        recent_repositories.append({
            "name": repo["name"],
            "description": repo.get("description"),
            "url": repo["html_url"],
            "language": repo.get("language"),
            "stars": repo["stargazers_count"],
            "forks": repo["forks_count"],
            "updated_at": repo["updated_at"]
        })

    return {
        "total_public_repositories": len(repositories),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "languages": dict(languages),
        "recent_repositories": recent_repositories
    }


# =====================================
# MAIN
# =====================================

def main():

    print("\nFetching GitHub profile data...\n")

    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        config = json.load(file)

    username = config["username"]

    print(f"GitHub username: {username}")

    user = github_request(
        f"https://api.github.com/users/{username}"
    )

    repositories = fetch_repositories(username)

    repository_data = process_repositories(repositories)

    github_data = {
        "username": username,
        "name": user.get("name"),
        "avatar_url": user.get("avatar_url"),
        "profile_url": user.get("html_url"),
        "bio": user.get("bio"),
        "location": user.get("location"),
        "public_repositories": user.get("public_repos", 0),
        "followers": user.get("followers", 0),
        "following": user.get("following", 0),
        "repository_statistics": repository_data,
        "last_updated": datetime.now(timezone.utc).isoformat()
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(github_data, file, indent=4, ensure_ascii=False)

    print("\nGitHub data fetched successfully!")
    print(f"Repositories: {github_data['public_repositories']}")
    print(f"Stars: {repository_data['total_stars']}")
    print(f"Forks: {repository_data['total_forks']}")
    print(f"Followers: {github_data['followers']}")
    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
