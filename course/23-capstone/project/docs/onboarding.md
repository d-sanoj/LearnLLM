# Onboarding

## 1. Set up (10 minutes)
```bash
git clone https://github.com/d-sanoj/LearnLLM.git
cd LearnLLM/course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]' --extra-index-url https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match
make check
```
Everything runs offline with the hashing embedder and `FakeLLM`. Real models are opt-in.

## 2. Run it (5 minutes)
```bash
SP_ENV=dev uvicorn support_platform.app:create_app --factory --reload
```
Open `http://localhost:8000/login?role=customer`, then ask a question. The API reference is at `/docs`.
