After looking over the recommendations proposed by both ChatGPT and DeepSeek, here are the recommendations that were implemented directly in the Google Colab.

## Implemented Changes / Recommendations
### 1. Minimal Prep Before Displaying
- Standardize columns by removing possible whitespace. (ChatGPT)
- Target column identification. (DeepSeek)
    - Count occurrences.
- Check uniqueness of (patient) ids of each dataset. (ChatGPT)

### 2. Display meaningful information
- Display original shape (# rows and # columns). (ChatGPT)
- Display list of all columns. (DeepSeek)
- Display dataset structure using `.head()`. (DeepSeek)

## Overall
The two LLMs provided a structured roadmap and strong foundation for the completion of the initial Data Discovery implementation. We used the recommended sections, particularly Dataset Inventory, Dataset Overview, Dataset Structure, Target Variable Exploration, and Initial Data Quality Assessment (see ChatGPT and DeepSeek responses in `prompts/step-2/0-data-discovery`), to determine which Python operations were needed. Each recommendation was translated into code to load the three datasets, inspect their dimensions and column names, display sample records, identify target columns, examine class distributions, and check for duplicate records and unique identifiers. Essentially, the recommendations established what needed to be investigated, while the Python code implemented how to investigate it.

## Comparison
DeepSeek provided an overview and a step-by-step, while ChatGPT went more in-dept with its analysis, and even provided some possible code snippets to use. Both LLMs were extremely valuable in the stage of data discovery, even if we decided to take a more brief route. They were both on the same track, and there was even some overlap in their recommendations, giving us more certainty and confidence when implementing this preliminary stage.
