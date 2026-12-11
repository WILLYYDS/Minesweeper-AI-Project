.PHONY: setup setup-backend setup-frontend dev backend frontend test benchmark build

setup: setup-backend setup-frontend

setup-backend:
	python3 -m venv backend/.venv
	backend/.venv/bin/pip install --upgrade pip
	backend/.venv/bin/pip install -r backend/requirements.txt

setup-frontend:
	cd frontend && npm install

backend:
	cd backend && .venv/bin/uvicorn minesweeper.api:app --reload --host 127.0.0.1 --port 8000

frontend:
	cd frontend && npm run dev

dev:
	@echo "Starting Backend (http://127.0.0.1:8000) and Frontend (http://localhost:5173)..."
	@(cd backend && .venv/bin/uvicorn minesweeper.api:app --reload --host 127.0.0.1 --port 8000) & \
	 (cd frontend && npm run dev) & \
	 wait

test:
	cd backend && .venv/bin/pytest -v

benchmark:
	cd backend && .venv/bin/python -m minesweeper.benchmark

build:
	cd frontend && npm run build
