import os
from pathlib import Path
from git import Repo
import subprocess
import time

# GitHub repository URL
REPO_URL = "https://github.com/tiknaa/devops-intern-task.git"

# Directory where the repository will be cloned
BASE_DIR = Path(__file__).resolve().parent

SOURCE_DIR = Path.home() / "devops-deployment" / "source"
# GitHub monitoring configuration
MONITOR_BRANCH = "main"
POLL_INTERVAL = 30

def clone_repository():

    print("\n========== GITHUB REPOSITORY CLONING ==========")

    # Create parent directory
    SOURCE_DIR.parent.mkdir(parents=True, exist_ok=True)

    if SOURCE_DIR.exists():

        print("Repository already exists.")

        repo = Repo(SOURCE_DIR)

        print("Pulling latest changes...")

        repo.remotes.origin.pull()

    else:

        print("Cloning repository...")

        repo = Repo.clone_from(REPO_URL, SOURCE_DIR)

    print("Repository cloned/updated successfully!")

    return SOURCE_DIR


def detect_language():

    print("\n========== LANGUAGE DETECTION ==========")

    source_path = clone_repository()

    html_file = source_path / "index.html"
    php_file = source_path / "index.php"

    if html_file.exists():

        print("HTML application detected.")

        return "html"

    elif php_file.exists():

        print("PHP application detected.")

        return "php"

    else:

        raise Exception(
            "Neither index.html nor index.php was found!"
        )

def build_docker_image(language):

    print("\n========== DOCKER IMAGE BUILDING ==========")

    if language == "html":

        dockerfile_content = """
FROM nginx:alpine
COPY . /usr/share/nginx/html/
EXPOSE 80
"""

    elif language == "php":

        dockerfile_content = """
FROM php:8.2-apache
COPY . /var/www/html/
EXPOSE 80
"""

    else:

        raise Exception("Unsupported application language")

    # Generate Dockerfile automatically

    dockerfile_path = SOURCE_DIR / "Dockerfile"

    with open(dockerfile_path, "w") as file:
        file.write(dockerfile_content)

    print("Dockerfile generated successfully!")

    # Build Docker image

    image_name = "devops-app:latest"

    print("Building Docker image...")

    subprocess.run(
        [
            "docker",
            "build",
            "-t",
            image_name,
            str(SOURCE_DIR)
        ],
        check=True
    )

    print("Docker image created successfully!")

    return image_name

def monitor_github():

    print("\n========== GITHUB CONTINUOUS MONITORING ==========")

    source_path = clone_repository()

    repo = Repo(source_path)

    # Get initial commit
    repo.remotes.origin.fetch()

    last_commit = repo.commit(
        f"origin/{MONITOR_BRANCH}"
    ).hexsha

    print("Initial commit:", last_commit)

    print("\nMonitoring GitHub for changes...")
    print("Checking every", POLL_INTERVAL, "seconds.")

    while True:

        try:

            time.sleep(POLL_INTERVAL)

            # Fetch latest changes
            repo.remotes.origin.fetch()

            latest_commit = repo.commit(
                f"origin/{MONITOR_BRANCH}"
            ).hexsha

            # Compare commits
            if latest_commit != last_commit:

                print("\nNEW GITHUB CHANGES DETECTED!")

                print("Previous commit:", last_commit)
                print("Latest commit:", latest_commit)

                # Switch to monitored branch
                repo.git.checkout(MONITOR_BRANCH)

                # Pull latest changes
                repo.remotes.origin.pull(MONITOR_BRANCH)

                print("\nRepository updated successfully!")

                # Update previous commit
                last_commit = latest_commit

                print("\nAutomation completed successfully!")

            else:

                print("\nNo changes detected.")

        except KeyboardInterrupt:

            print("\nGitHub monitoring stopped.")

            break

        except Exception as e:

            print("\nMonitoring error:", e)

            time.sleep(10)


if __name__ == "__main__":

    monitor_github()