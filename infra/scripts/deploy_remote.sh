#!/usr/bin/env bash
set -euo pipefail

: "${EC2_HOST:?EC2_HOST is required}"
: "${EC2_USER:?EC2_USER is required}"
: "${EC2_APP_DIR:?EC2_APP_DIR is required}"
: "${RDS_DB_PASSWORD:?RDS_DB_PASSWORD is required}"

IMAGE_TAG="${CI_COMMIT_SHA:-latest}"
DEPLOY_BRANCH="${CI_COMMIT_REF_NAME:-shank_ci/cd}"
AWS_REGION="${AWS_DEFAULT_REGION:-ap-south-1}"
ECR_REGISTRY="723920043618.dkr.ecr.ap-south-1.amazonaws.com"

mkdir -p ~/.ssh
chmod 700 ~/.ssh

if [ -n "${SSH_KNOWN_HOSTS:-}" ]; then
  printf '%s\n' "$SSH_KNOWN_HOSTS" > ~/.ssh/known_hosts
else
  ssh-keyscan -H "$EC2_HOST" >> ~/.ssh/known_hosts
fi

ssh "$EC2_USER@$EC2_HOST" "
  set -euo pipefail
  cd '$EC2_APP_DIR'

  # Keep EC2 checkout aligned with the branch that triggered this pipeline.
  # Stash local EC2-only edits first so branch switches do not fail.
  if ! git diff --quiet || ! git diff --cached --quiet; then
    git stash push --include-untracked -m 'ci-deploy-auto-stash'
  fi

  git fetch --all --prune
  if git show-ref --verify --quiet 'refs/heads/$DEPLOY_BRANCH'; then
    git checkout '$DEPLOY_BRANCH'
  else
    git checkout -b '$DEPLOY_BRANCH' 'origin/$DEPLOY_BRANCH'
  fi
  git pull --ff-only origin '$DEPLOY_BRANCH'

  cd infra
  export IMAGE_TAG='$IMAGE_TAG'
  export RDS_DB_PASSWORD='$RDS_DB_PASSWORD'

  aws ecr get-login-password --region '$AWS_REGION' | docker login --username AWS --password-stdin '$ECR_REGISTRY'

  docker compose -f docker-compose.local-services.yml pull user_service project_service notification_service search_service caddy
  docker compose -f docker-compose.local-services.yml up -d user_service project_service notification_service search_service caddy
"