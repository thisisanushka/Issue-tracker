#!/bin/bash
set -euo pipefail

BOOTSTRAP_SERVER="${KAFKA_BOOTSTRAP_SERVERS:-kafka:9092}"

# Wait until the broker accepts admin requests before creating topics.
for i in $(seq 1 60); do
  if /opt/kafka/bin/kafka-topics.sh --bootstrap-server "${BOOTSTRAP_SERVER}" --list >/dev/null 2>&1; then
    break
  fi
  sleep 2
done

/opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server "${BOOTSTRAP_SERVER}" \
  --create \
  --if-not-exists \
  --topic "${KAFKA_TOPIC_NOTIFICATIONS}" \
  --partitions 1 \
  --replication-factor 1

/opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server "${BOOTSTRAP_SERVER}" \
  --create \
  --if-not-exists \
  --topic "${KAFKA_TOPIC_SEARCH}" \
  --partitions 1 \
  --replication-factor 1

/opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server "${BOOTSTRAP_SERVER}" \
  --create \
  --if-not-exists \
  --topic "${KAFKA_TOPIC_NOTIFICATIONS_DLQ}" \
  --partitions 1 \
  --replication-factor 1

echo "Kafka topics initialized on ${BOOTSTRAP_SERVER}: ${KAFKA_TOPIC_NOTIFICATIONS}, ${KAFKA_TOPIC_SEARCH}, ${KAFKA_TOPIC_NOTIFICATIONS_DLQ}"
