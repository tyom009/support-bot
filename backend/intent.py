from gliclass import GLiClassModel, ZeroShotClassificationPipeline


# Configuration
# ---------------------------------------------------------

MODEL_NAME = "knowledgator/gliclass-modern-base-v3.0"

INTENT_LABELS = [
    "greeting",
    "support question",
    "human request"
]


# Load GLiClass model
# ---------------------------------------------------------

model = GLiClassModel.from_pretrained(MODEL_NAME)

pipeline = ZeroShotClassificationPipeline(
    model=model,
    tokenizer=MODEL_NAME,
    classification_type="single-label"
)


# Classify intent
# ---------------------------------------------------------

def classify_intent(message):
    result = pipeline(
        message,
        INTENT_LABELS
    )

    prediction = result[0][0]

    return {
        "intent": prediction["label"],
        "score": prediction["score"]
    }