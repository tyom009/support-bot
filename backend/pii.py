from gliner import GLiNER


# Configuration
# ---------------------------------------------------------

MODEL_NAME = "urchade/gliner_multi_pii-v1"

PII_LABELS = [
    "person",
    "email",
    "phone number"
]


# Load GLiNER model
# ---------------------------------------------------------

model = GLiNER.from_pretrained(MODEL_NAME)


# Detect PII
# ---------------------------------------------------------

def detect_pii(message, threshold=0.5):
    entities = model.predict_entities(
        message,
        PII_LABELS,
        threshold=threshold
    )

    return entities


# Redact PII
# ---------------------------------------------------------

def redact_pii(message, threshold=0.5):
    entities = detect_pii(message, threshold)

    redacted_message = message

    # Replace from the end of the message so character positions
    # of earlier entities do not change.
    entities = sorted(
        entities,
        key=lambda entity: entity["start"],
        reverse=True
    )

    for entity in entities:
        start = entity["start"]
        end = entity["end"]
        label = entity["label"]

        placeholder = f"[{label.upper().replace(' ', '_')}]"

        redacted_message = (
            redacted_message[:start]
            + placeholder
            + redacted_message[end:]
        )

    return redacted_message