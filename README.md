# Plant Seeds Cook Website

**Plant Seeds Cook LLC** is a small team of creative developers passionate about learning and building cool projects. This website showcases our work and serves as our company's digital presence.

## Project Overview

A professional website built with HTML, CSS, and Flask backend, designed to showcase our team's capabilities and current projects.

## Features

- Clean, responsive design
- Team page with member profiles
- Services and technologies showcase
- Flask backend with Jinja2 templating
- Docker containerization ready

## Tech Stack

- **Frontend:** HTML5, CSS3, JavaScript
- **Backend:** Python Flask with Jinja2
- **Deployment:** Docker
- **Version Control:** Git

## Getting Started

### Prerequisites

- Python 3.8 or higher
- Git

### Local Development Setup

1. **Create a virtual environment**

   ```bash
   python3 -m venv venv
   ```

2. **Activate the virtual environment**

   ```bash
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the development server**

   ```bash
   python run_dev.py
   ```

5. **View the site**
   - Open your browser to `http://localhost:5000`

### Quick Start (After Initial Setup)

Once you've done the setup above once, you only need to:

```bash
source venv/bin/activate
python run_dev.py
```

### Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

GitHub Actions runs the tests and builds the Docker image on every pull request.

### Docker (Optional)

```bash
docker compose up --build
```

This runs the production image (gunicorn) at `http://127.0.0.1:8082`.

### Notes

- Development server runs on port 5000 by default
- Production runs on the `g-unit` home server behind a Cloudflare Tunnel. Deploys are manual: `bash scripts/deploy.sh` on the server. See [DEPLOY.md](DEPLOY.md).
- Project and team data can be easily updated via `projects_data.py` and `team_data.py`

## License

This project is licensed under the [MIT License](https://opensource.org/licenses/MIT).

## Contact

For questions or collaboration opportunities, contact us at <hello@plantseedscook.com>
