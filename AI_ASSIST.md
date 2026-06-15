# AI Assistance Log

Document every time you used an AI tool during this project: what you asked, what it gave you, and what you changed before using it.

This is not about proving you worked hard. It is about building the habit of treating AI output as a first draft, not a final answer.

## Tools used

- Gemini (AI Collaborator)

## Log

### Entry 1: Schema updates and Testing Framework

*What I asked:*
I asked how to update the Pydantic schemas in models.py and the unit tests in test_models.py to correctly accept and validate the three target cities: Amsterdam, Rotterdam, and Utrecht.

*What it gave me:*
It provided a complete list of valid city names within an Enum structure and an updated testing dataset that maps explicitly to these three Dutch cities.

*What I changed:*
I reviewed the provided test assertions to ensure they perfectly align with the expected HTTP response fields from the Open-Meteo API structure.

---

### Entry 2: Data Transformation using Pandas

*What I asked:*
I requested assistance to handle the specific Pandas transformations required by the instructions: parsing timestamps into Python datetimes and dynamically deriving a new status column based on humidity thresholds.

*What it gave me:*
It provided code using pd.to_datetime() for timestamp normalization and a custom lambda function targeting the humidity array to create a new humidity_status feature.

*What I changed:*
I adjusted the conditional thresholds within the lambda logic to make sure the labels (High, Moderate, Low) map exactly to the engineering specifications of our data pipeline.