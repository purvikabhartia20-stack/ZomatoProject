# Problem Statement: AI-Powered Restaurant Recommendation System (Zomato Use Case)

Build an AI-powered restaurant recommendation service inspired by Zomato.  
The system should combine structured restaurant data with a Large Language Model (LLM) to deliver personalized, high-quality recommendations based on user preferences.

## Objective

Design and implement an application that:

- Accepts user preferences (location, budget, cuisine, ratings, and custom needs)
- Uses a real-world restaurant dataset
- Leverages an LLM to generate human-like, personalized recommendations
- Presents results in a clear and useful format

## System Workflow

### 1. Data Ingestion

- Load and preprocess the Zomato dataset from Hugging Face:  
  [https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation)
- Extract key fields such as:
  - Restaurant name
  - Location
  - Cuisine
  - Estimated cost
  - Rating

### 2. User Input

Collect the following preferences from the user:

- Location (e.g., Delhi, Bangalore)
- Budget (low, medium, high)
- Preferred cuisine (e.g., Italian, Chinese)
- Minimum rating
- Additional preferences (e.g., family-friendly, quick service)

### 3. Integration Layer

- Filter restaurant data based on user inputs
- Prepare structured restaurant candidates for the LLM
- Create a prompt that helps the LLM compare and rank options effectively

### 4. Recommendation Engine

Use the LLM to:

- Rank the most relevant restaurants
- Explain why each recommendation matches the user profile
- Optionally provide a short summary of top choices

### 5. Output Display

Present top recommendations in a user-friendly format with:

- Restaurant name
- Cuisine
- Rating
- Estimated cost
- AI-generated explanation

## Phase-Wise Architecture

Detailed phase-wise architecture is available in:

- [`docs/phase-wise-architecture.md`](docs/phase-wise-architecture.md)
- [`docs/edge-cases.md`](docs/edge-cases.md)

