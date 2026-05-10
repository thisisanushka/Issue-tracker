# Project Management Platform

## About the Project
  This application enables teams to manage projects, track issues, search across resources, and receive real-time notifications. Built with microservices architecture for scalability and maintainability.

### Key Features
* **Issue Tracking:** Create, manage, and collaborate on project issues with status tracking and analytics. Collaborate. 
* **Real-time Notifications:** Instant notification service for project updates and mentions 
* **User Management:** Secure authentication and user workspace management
* **Project Organization:** Hierarchical project structure with role-based access

### Tech Stack
* **Frontend:** React 19, TypeScript, Vite, Zustand, TailwindCSS
* **Backend:** Python FastAPI microservices (Project, User, Search, Notification)
* **Database:** PostgreSQL 16
* **Search:** Meilisearch
* **Cache/Queue:** Redis, Kafka
* **Infrastructure:** Docker, Docker Compose
* **Deployment** AWS
---

## Getting Started

### Prerequisites
* Git
* Docker & Docker Compose
* Node.js + pnpm or npm
* Python 3.11+

### Installation and Development Setup

```shell
# 1. Clone and setup environment
git clone https://git.epam.com/karan_grover/project-3
cd project-3
./infra/scripts/dev_setup.bat

# 2. Start services
cd ./infra
docker compose -f "docker-compose.local-services.yml" up -d

# 3. Start frontend
cd ../frontend
pnpm install
pnpm dev
```

---

## Testing

```shell
# Frontend linting and type-checking
cd frontend
pnpm lint
pnpm build

# backend linting and type checking
ruff check

# both frontend and backend together 
pre-commit run --all-files 

# Backend tests
cd backend/services/<service_name>
uv sync --extra test
pytest
```

---

## Contributions 

* **Anushka Singh**
* **Harsh Telure**
* **Shashank Samala**
* **Yash Dhadod**

## Owner 

* **Karan Grover**

--- 